"""Gemini adapter regression tests: mocked network, rollback every fixture."""
import json
from unittest.mock import patch
import requests
from odoo.exceptions import UserError
from odoo.addons.petcare_ai_assistant.tests_acceptance import fixtures, good_response


def run(env):
    results = []
    class Rollback(Exception):
        pass
    class Response:
        status_code = 200
        def __init__(self, body):
            self.body = body
        def __enter__(self):
            return self
        def __exit__(self, *args):
            pass
        def raise_for_status(self):
            pass
        def iter_content(self, size):
            yield json.dumps(self.body, ensure_ascii=False).encode()
    try:
        with env.cr.savepoint():
            Advice = env['petcare.ai.advice']
            wh, partner, pet, cat, product_factory = fixtures(env)
            product = product_factory('GEMINI')
            config = {'provider':'gemini','model':'gemini-3.1-flash-lite','key':'test-only-gemini'}
            def good(*args, **kwargs):
                response = good_response(*args, **kwargs)
                response.body['candidates'][0]['content']['parts'].insert(0,
                    {'text':'Nội dung suy nghĩ không được hiển thị','thought':True})
                return response
            with patch.object(type(Advice),'_api_config',return_value=config):
                with patch('requests.post',side_effect=good) as post:
                    wizard = Advice.create({'pet_id':pet.id})
                    wizard.action_generate()
                    assert wizard.status=='api' and 'suy nghĩ' not in wizard.advice
                    assert product in wizard.product_ids and len(wizard.product_ids)<=3
                    assert post.call_args.args[0]=='https://generativelanguage.googleapis.com/v1beta/models/gemini-3.1-flash-lite:generateContent'
                    assert post.call_args.kwargs['headers']=={'x-goog-api-key':'test-only-gemini'}
                    body=post.call_args.kwargs['json']
                    data=json.loads(body['contents'][0]['parts'][0]['text'])
                    assert set(data)=={'species','weight_kg','coat','products'}
                    assert body['generationConfig']['maxOutputTokens']==2048
                    assert body['generationConfig']['responseMimeType']=='application/json'
                results.append({'id':'G01','result':'PASS','mode':'MOCK_GEMINI_SUCCESS','detail':'Native generateContent URL/header/payload; Vietnamese text, thought parts excluded; <=3 products'})
                for body in [{}, {'candidates':[]}, {'candidates':[{'finishReason':'SAFETY'}]}, {'candidates':[{'finishReason':'MAX_TOKENS'}]}, {'candidates':['invalid']}, {'candidates':[{'finishReason':'STOP','content':{'parts':['invalid']}}]}]:
                    with patch('requests.post',return_value=Response(body)):
                        wizard=Advice.create({'pet_id':pet.id});wizard.action_generate()
                        assert wizard.status=='fallback'
                results.append({'id':'G02','result':'PASS','mode':'MOCK_GEMINI_BAD_RESPONSE','detail':'Empty/blocked/truncated/malformed response returns labelled fallback'})
                for error in [requests.Timeout(),requests.HTTPError(),requests.ConnectionError()]:
                    with patch('requests.post',side_effect=error):
                        wizard=Advice.create({'pet_id':pet.id});wizard.action_generate()
                        assert wizard.status=='fallback' and 'test-only' not in wizard.detail+wizard.advice
                results.append({'id':'G03','result':'PASS','mode':'MOCK_GEMINI_ERROR','detail':'Timeout, HTTP and connection errors safely fall back'})
            params=env['ir.config_parameter'].sudo()
            params.set_param('petcare_ai.api_key','test-only-openai')
            params.set_param('petcare_ai.gemini.api_key','')
            cfg=env['petcare.ai.config'].create({'provider':'gemini','model_name':'gemini-3.1-flash-lite','new_key':'test-only-gemini'})
            cfg.action_save()
            assert not cfg.new_key
            assert params.get_param('petcare_ai.api_key')=='test-only-openai'
            with patch.dict('os.environ',{'PETCARE_AI_API_KEY':'','PETCARE_GEMINI_API_KEY':'','PETCARE_GEMINI_MODEL':''}):
                actual=Advice._api_config()
                assert actual['provider']=='gemini' and actual['key']=='test-only-gemini'
                params.set_param('petcare_ai.gemini.api_key','')
                assert not Advice._api_config()['key'], 'Gemini must never reuse an OpenAI key'
            results.append({'id':'G04','result':'PASS','mode':'CONFIG_ISOLATION','detail':'Keys kept separate; changing provider clears typed key; saved key not redisplayed'})
            cfg=env['petcare.ai.config'].create({'provider':'gemini','model_name':'someone@example.com'})
            try:
                cfg.action_save()
                raise AssertionError('Email accepted as model')
            except UserError:
                pass
            cfg=env['petcare.ai.config'].create({'provider':'gemini','model_name':'gemini-3.1-flash-lite','new_key':'unsaved-test-only'})
            cfg.provider='openai';cfg._onchange_provider()
            assert not cfg.new_key
            results.append({'id':'G05','result':'PASS','mode':'CONFIG_VALIDATION','detail':'Email rejected as model; provider change clears unsaved key'})
            raise Rollback()
    except Rollback:
        pass
    return {'tests':results,'passed':len(results),'live_gemini_called':False,'fixtures':'rolled back'}
