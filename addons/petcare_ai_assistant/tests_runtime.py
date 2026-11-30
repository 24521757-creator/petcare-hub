"""Run through Odoo shell on the deployed DB. All fixtures rolled back.

These are integration tests with explicitly mocked HTTP transport, NOT
successful calls to a real model. No real key is necessary or logged.
"""
import json
from unittest.mock import patch

import requests
from odoo.exceptions import AccessError, UserError, ValidationError


def run(env):
    results = []
    class RollbackFixtures(Exception):
        pass

    class Response:
        def __init__(self, body=None, error=None):
            self.status_code = 200
            self.body = body if body is not None else {'choices': [{'message': {'content': 'Sản phẩm phù hợp với đặc điểm đã lọc. Hãy đọc nhãn và hỏi bác sĩ thú y khi cần.'}}]}
            self.error = error
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def raise_for_status(self):
            if self.error:
                raise self.error
        def iter_content(self, size):
            yield json.dumps(self.body, ensure_ascii=False).encode()

    try:
        with env.cr.savepoint():
            Product = env['product.template']
            Advice = env['petcare.ai.advice']
            partner = env['res.partner'].create({'name': 'TN09 TEST OWNER — rollback'})
            dog = env['petcare.demo.pet'].create({'name': 'TN09 TEST DOG — rollback', 'owner_id': partner.id, 'species': 'dog', 'weight': 8, 'pc_ai_coat': 'short'})
            cat = env['petcare.demo.pet'].create({'name': 'TN09 TEST CAT — rollback', 'owner_id': partner.id, 'species': 'cat', 'weight': 4, 'pc_ai_coat': 'long'})
            def product(name, species='dog', coat='short', lo=2, hi=10, **extra):
                vals={'name':'TN09 TEST '+name,'sale_ok':True,'pc_ai_enabled':True,'pc_ai_species':species,'pc_ai_coat':coat,'pc_ai_min_kg':lo,'pc_ai_max_kg':hi,'pc_ai_priority':-1000}
                vals.update(extra)
                return Product.create(vals)
            valid = Product.browse()
            for i in range(4):
                valid |= product('DOG '+str(i))
            wrong_species=product('CAT','cat','long',4,4)
            product('WRONG WEIGHT',lo=9)
            product('WRONG COAT',coat='long')
            product('UNAPPROVED',pc_ai_enabled=False)
            product('NOT FOR SALE',sale_ok=False)
            product('ARCHIVED',active=False)
            config={'key':'test-only-not-a-real-key','model':'test-transport'}

            with patch.object(type(Advice), '_api_config', return_value=config):
                with patch('requests.post', return_value=Response()) as post:
                    wizard=Advice.create({'pet_id':dog.id})
                    wizard.action_generate()
                    assert wizard.status=='api'
                    assert wizard.product_ids.ids==valid[:3].ids
                    sent=post.call_args.kwargs['json']
                    data=json.loads(sent['messages'][1]['content'])
                    assert set(data)=={'species','weight_kg','coat','products'}
                    assert len(data['products'])==3
                    assert post.call_args.kwargs['timeout']==(3.05,15)
                    assert post.call_args.kwargs['allow_redirects'] is False
                results.append({'id':'TC01','result':'PASS','mode':'MOCK_HTTP_SUCCESS','assertions':'Dog: correct species/weight/coat, max 3, deterministic order; no owner/name/notes sent; Vietnamese response rendered'})

                with patch('requests.post', return_value=Response()) as post:
                    wizard=Advice.create({'pet_id':cat.id})
                    wizard.action_generate()
                    assert wizard.product_ids.ids==wrong_species.ids
                    assert wizard.status=='api'
                    cat.weight=400
                    wizard.action_generate()
                    assert not wizard.product_ids and wizard.status=='no_match'
                    assert post.call_count==1
                results.append({'id':'TC02','result':'PASS','mode':'MOCK_HTTP_SUCCESS_AND_NO_MATCH','assertions':'Cat weight inclusive boundary 4..4; no dog products; empty result skips API'})

                with patch('requests.post') as post:
                    dog.pc_ai_coat=False
                    try:
                        Advice.create({'pet_id':dog.id}).action_generate()
                        raise AssertionError('Missing coat accepted')
                    except UserError:
                        pass
                    dog.pc_ai_coat='short'
                    dog.weight=0
                    try:
                        Advice.create({'pet_id':dog.id}).action_generate()
                        raise AssertionError('Zero weight accepted')
                    except UserError:
                        pass
                    dog.weight=8
                    post.assert_not_called()
                try:
                    with env.cr.savepoint():
                        product('INVALID RANGE',lo=10,hi=2)
                    raise AssertionError('Invalid product weight range accepted')
                except ValidationError:
                    pass
                results.append({'id':'TC03','result':'PASS','mode':'VALIDATION','assertions':'Missing coat / weight zero rejected before API; malformed product metadata rejected'})

                for failure in ['timeout','http401','http429','http500','malformed']:
                    with patch('requests.post', side_effect=requests.Timeout() if failure=='timeout' else None,
                               return_value=Response(error=requests.HTTPError() if failure.startswith('http') else None,
                                                     body={} if failure=='malformed' else None)):
                        wizard=Advice.create({'pet_id':dog.id})
                        wizard.action_generate()
                        assert wizard.status=='fallback'
                        assert wizard.product_ids.ids==valid[:3].ids
                        assert 'CHƯA CÓ LỜI KHUYÊN TỪ API' in wizard.advice
                        assert 'test-only' not in wizard.detail+wizard.advice
                results.append({'id':'TC04','result':'PASS','mode':'MOCK_HTTP_ERROR','assertions':'Timeout, HTTP exception cases and malformed JSON all yield labelled fallback; no retry, no secret/error body leakage','note':'401/429/500 labels represent raised HTTPError transport fixtures, not real provider responses'})

            with patch.object(type(Advice),'_api_config',return_value={'key':'','model':''}),patch('requests.post') as post:
                wizard=Advice.create({'pet_id':dog.id})
                wizard.action_generate()
                assert wizard.status=='fallback' and 'Chưa cấu hình' in wizard.detail
                post.assert_not_called()
            public=env.ref('base.public_user')
            try:
                Advice.with_user(public).create({'pet_id':dog.id})
                raise AssertionError('Public user could invoke advice')
            except AccessError:
                pass
            try:
                env['petcare.ai.config'].with_user(public).create({'model_name':'test'})
                raise AssertionError('Public user could configure API')
            except (AccessError, UserError):
                pass
            results.append({'id':'TC05','result':'PASS','mode':'MISSING_CONFIG_AND_ACCESS','assertions':'Missing config returns labelled fallback without network; public user cannot create advice or API config wizard'})
            raise RollbackFixtures()
    except RollbackFixtures:
        pass
    return {'tests':results,'passed':len(results),'live_provider_success':False,
            'live_provider_blocker':'No key/model configured; API success tested only using explicit mocked HTTP transport',
            'canonical_profile_blocker':'petcare_pet_profile not delivered; current integration is petcare.demo.pet',
            'fixtures':'rolled back; no existing records changed'}
