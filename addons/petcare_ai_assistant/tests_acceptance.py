"""Five UC10 acceptance groups; mocked HTTP, real ORM, rollback all fixtures."""
import json
from uuid import uuid4
from unittest.mock import patch

import requests
from odoo import fields
from odoo.exceptions import AccessError, UserError, ValidationError


class Response:
    def __init__(self, body=None, status=200):
        self.body, self.status_code = body or {}, status

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def raise_for_status(self):
        if self.status_code >= 400:
            response = requests.Response()
            response.status_code = self.status_code
            raise requests.HTTPError(response=response)

    def iter_content(self, size):
        yield json.dumps(self.body, ensure_ascii=False).encode()


def good_response(*args, **kwargs):
    body = kwargs['json']
    gemini = 'contents' in body
    payload = json.loads(body['contents'][0]['parts'][0]['text'] if gemini
                         else body['messages'][1]['content'])
    text = json.dumps({'items': [{'id': p['id'], 'advice': ' '.join(reversed(p['verified_sentences']))}
                                 for p in payload['products']]}, ensure_ascii=False)
    return (Response({'candidates': [{'finishReason': 'STOP', 'content': {'parts': [{'text': text}]}}]})
            if gemini else Response({'choices': [{'message': {'content': text}}]}))


def fixtures(env):
    wh = env['stock.warehouse'].search([('company_id', '=', env.company.id)], limit=1)
    assert wh, 'Existing company warehouse required.'
    partner = env['res.partner'].create({'name': 'TN09 TEST OWNER — rollback'})
    dog = env['petcare.demo.pet'].create({'name': 'TN09 TEST DOG — rollback',
        'owner_id': partner.id, 'species': 'dog', 'weight': 8, 'pc_ai_coat': 'short'})
    cat = env['petcare.demo.pet'].create({'name': 'TN09 TEST CAT — rollback',
        'owner_id': partner.id, 'species': 'cat', 'weight': 4, 'pc_ai_coat': 'long'})

    def product(name, species='dog', coat='short', lo=2, hi=10, qty=5, warehouse=None, **extra):
        vals = {'name': 'TN09 TEST ' + name, 'type': 'consu', 'is_storable': True,
            'sale_ok': True, 'website_published': True, 'list_price': 100000,
            'pc_ai_enabled': True, 'pc_ai_species': species, 'pc_ai_coat': coat,
            'pc_ai_min_kg': lo, 'pc_ai_max_kg': hi, 'pc_ai_priority': -2147483000,
            'pc_ai_source_url': 'https://example.invalid/tn09-fixture-only',
            'pc_ai_source_note': 'TEST: dữ liệu giả lập phần mềm, không phải dữ liệu nhà sản xuất.',
            'pc_ai_checked_on': fields.Date.today()}
        vals.update(extra)
        p = env['product.template'].create(vals)
        if qty and p.is_storable and p.active:
            env['stock.quant']._update_available_quantity(
                p.product_variant_id, (warehouse or wh).lot_stock_id, qty)
        return p

    return wh, partner, dog, cat, product


def counts(env):
    return {'products': env['product.template'].with_context(active_test=False).search_count([]),
            'orders': env['sale.order'].search_count([]),
            'demo_pets': env['petcare.demo.pet'].with_context(active_test=False).search_count([])}


def run(env):
    before, results = counts(env), []

    class RollbackFixtures(Exception):
        pass

    try:
        with env.cr.savepoint():
            Advice = env['petcare.ai.advice']
            wh, partner, dog, cat, product = fixtures(env)
            # Invalid early candidates detect the limit-before-stock regression.
            product('OUT OF STOCK', qty=0)
            reserved = product('FULLY RESERVED')
            env['stock.quant']._gather(reserved.product_variant_id, wh.lot_stock_id, strict=True).write(
                {'reserved_quantity': 5})
            product('UNPUBLISHED', website_published=False)
            product('WRONG COAT', coat='long')
            product('WRONG WEIGHT', lo=9)
            product('UNAPPROVED', pc_ai_enabled=False)
            product('NOT FOR SALE', sale_ok=False)
            product('ARCHIVED', active=False)
            product('UNTRACKED', qty=0, is_storable=False)
            valid = env['product.template']
            for i in range(4):
                valid |= product('DOG ' + str(i))
            cat_product = product('CAT', species='cat', coat='long', lo=4, hi=4)
            config = {'provider': 'openai', 'key': 'test-only', 'model': 'test-transport'}
            with patch.object(type(Advice), '_api_config', return_value=config):
                with patch('requests.post', side_effect=good_response) as post:
                    wizard = Advice.create({'pet_id': dog.id, 'warehouse_id': wh.id})
                    wizard.action_generate()
                    assert wizard.status == 'api' and wizard.product_ids.ids == valid[:3].ids
                    sent = json.loads(post.call_args.kwargs['json']['messages'][1]['content'])
                    assert set(sent) == {'species', 'weight_kg', 'coat', 'products'}
                    assert all(set(p) == {'id', 'name', 'verified_sentences'} for p in sent['products'])
                    assert post.call_args.kwargs['timeout'] == (3.05, 15)
                    assert post.call_args.kwargs['allow_redirects'] is False
                results.append({'id': 'NT01', 'result': 'PASS', 'mode': 'ODOO_MOCK_HTTP',
                    'detail': '3 eligible stocked/source-reviewed products; only allowed Vietnamese facts; minimal payload.'})

                other_wh = env['stock.warehouse'].create({'name': 'TN09 TEST OTHER WH',
                    'code': 'T9' + uuid4().hex[:3], 'company_id': env.company.id})
                other = product('OTHER WAREHOUSE', warehouse=other_wh)
                assert not wizard._available_for_advice(other)
                assert wizard._select_products().ids == valid[:3].ids
                cat_wizard = Advice.create({'pet_id': cat.id, 'warehouse_id': wh.id})
                assert cat_product in cat_wizard._select_products()
                cat.weight = 4.01
                assert cat_product not in cat_wizard._select_products()
                cat.weight = 4
                service = product('SERVICE', species='cat', coat='long', lo=4, hi=4,
                    qty=0, type='service', is_storable=False)
                assert cat_wizard._available_for_advice(service)
                results.append({'id': 'NT02', 'result': 'PASS', 'mode': 'ODOO_STOCK_BOUNDARY',
                    'detail': 'Zero/reserved/untracked/other-warehouse/hidden/archived/non-sale/wrong traits excluded BEFORE Top3; inclusive boundary; service bypasses physical stock, not booking availability.'})

                with patch('requests.post') as post:
                    dog.pc_ai_coat = False
                    try:
                        Advice.create({'pet_id': dog.id}).action_generate()
                        raise AssertionError('Missing coat accepted')
                    except UserError:
                        pass
                    dog.pc_ai_coat, dog.weight = 'short', 400
                    empty = Advice.create({'pet_id': dog.id})
                    empty.action_generate()
                    assert empty.status == 'no_match' and not empty.product_ids
                    dog.weight = 8
                    post.assert_not_called()
                for invalid in [{'pc_ai_source_url': False}, {'pc_ai_source_note': False},
                                {'pc_ai_checked_on': False}, {'pc_ai_min_kg': 10, 'pc_ai_max_kg': 2}]:
                    try:
                        with env.cr.savepoint():
                            product('INVALID APPROVAL', **invalid)
                        raise AssertionError('Invalid metadata accepted')
                    except ValidationError:
                        pass
                results.append({'id': 'NT03', 'result': 'PASS', 'mode': 'ODOO_VALIDATION',
                    'detail': 'Missing pet data and no match skip API; invalid approval URL/note/date/range rejected.'})

                branches = []
                for kind in ['timeout', 'http400', 'http403', 'http404', 'http429', 'http503', 'malformed', 'invented_benefit', 'duplicate_id']:
                    def bad_response(*args, **kwargs):
                        if kind == 'timeout':
                            raise requests.Timeout()
                        if kind.startswith('http'):
                            return Response(status=int(kind[4:]))
                        if kind == 'malformed':
                            return Response({})
                        data = json.loads(kwargs['json']['messages'][1]['content'])
                        items = [{'id': p['id'], 'advice': ' '.join(p['verified_sentences'])} for p in data['products']]
                        if kind == 'invented_benefit':
                            items[0]['advice'] += ' Sản phẩm giúp chữa bệnh và bổ sung dưỡng chất.'
                        else:
                            items[1]['id'] = items[0]['id']
                        return Response({'choices': [{'message': {'content': json.dumps({'items': items})}}]})
                    with patch('requests.post', side_effect=bad_response):
                        w = Advice.create({'pet_id': dog.id})
                        w.action_generate()
                        assert w.status == 'fallback' and w.product_ids.ids == valid[:3].ids
                        assert 'chữa bệnh' not in w.advice and 'test-only' not in w.detail + w.advice
                        if kind == 'http503':
                            assert 'tạm thời' in w.detail
                        if kind == 'http404':
                            assert 'model' in w.detail.lower() and '404' in w.detail
                        if kind in ('invented_benefit', 'duplicate_id'):
                            assert 'không khớp căn cứ' in w.detail
                        branches.append({'case': kind, 'result': 'PASS'})
                results.append({'id': 'NT04', 'result': 'PASS', 'mode': 'MOCK_FAILURES_CONTENT_CHECK',
                    'detail': 'Explicit fallback; unsupported claim/duplicate ID rejected, even in otherwise valid JSON.',
                    'branches': branches})

            groups_field = 'group_ids' if 'group_ids' in env['res.users']._fields else 'groups_id'
            staff = env['res.users'].with_context(no_reset_password=True,
                mail_create_nosubscribe=True, tracking_disable=True).create({
                    'name': 'TN09 TEST UC10 STAFF', 'login': 'tn09-' + uuid4().hex + '@example.invalid',
                    'company_id': env.company.id, 'company_ids': [(6, 0, [env.company.id])],
                    groups_field: [(6, 0, [env.ref('petcare_ai_assistant.group_uc10_staff').id,
                                         env.ref('product.group_product_manager').id])]})
            denied = []
            operations = {
                'create_template': lambda: env['product.template'].with_user(staff).create({'name': 'FORBIDDEN'}),
                'write_template': lambda: valid[0].with_user(staff).write({'name': 'FORBIDDEN'}),
                'archive_template': lambda: valid[0].with_user(staff).action_archive(),
                'unlink_template': lambda: valid[0].with_user(staff).unlink(),
                'write_variant': lambda: valid[0].product_variant_id.with_user(staff).write({'default_code': 'FORBIDDEN'}),
                'unlink_variant': lambda: valid[0].product_variant_id.with_user(staff).unlink(),
            }
            for name, action in operations.items():
                try:
                    action()
                    raise AssertionError('Staff write accepted: ' + name)
                except AccessError:
                    denied.append(name)
            assert valid[0].with_user(staff).name
            with patch.object(type(Advice), '_api_config', return_value={'key': '', 'model': ''}), patch('requests.post') as post:
                w = Advice.with_user(staff).create({'pet_id': dog.id, 'warehouse_id': wh.id})
                w.action_generate()
                assert w.status == 'fallback'
                post.assert_not_called()
            for model, user in [('petcare.ai.config', staff), ('petcare.ai.advice', env.ref('base.public_user'))]:
                try:
                    env[model].with_user(user).create({'model_name': 'test'} if model.endswith('config') else {'pet_id': dog.id})
                    raise AssertionError('Forbidden wizard created')
                except (AccessError, UserError):
                    pass
            valid[0].write({'pc_ai_priority': -2147482999})  # Admin positive control.
            with patch.object(type(env['mail.mail']), 'send', return_value=True):
                orders = env['sale.order'].with_user(staff).with_context(
                    tracking_disable=True, mail_create_nosubscribe=True, mail_notify_force_send=False)
                order = orders.create({'name': 'TN09 TEST ORDER — rollback', 'partner_id': partner.id,
                    'order_line': [(0, 0, {'product_id': valid[0].product_variant_id.id,
                                         'product_uom_qty': 1, 'price_unit': 100000})]})
                order.action_confirm()
                assert order.state == 'sale' and order.picking_ids
                picking = order.picking_ids[0]
                picking.action_assign()
                picking.move_ids.write({'quantity': 1, 'picked': True})
                picking.with_context(skip_backorder=True).button_validate()
                assert picking.state == 'done'
                assert not order.sudo().transaction_ids  # Auditor reads a field restricted to accounting groups.
                cancelled = orders.create({'name': 'TN09 TEST CANCELLED — rollback', 'partner_id': partner.id})
                cancelled.action_cancel()
                try:
                    cancelled.action_confirm()
                    raise AssertionError('Cancelled order confirmed')
                except UserError:
                    pass
            results.append({'id': 'NT05', 'result': 'PASS', 'mode': 'ODOO_ROLE_AND_TEST_ORDER',
                'staff_denied_operations': denied,
                'detail': 'Staff writes blocked despite Product Manager ACL; Staff can read/advice/process NEW test order through delivery done; cancelled order rejected; no payment created; email sending mocked.'})
            raise RollbackFixtures()
    except RollbackFixtures:
        pass
    after = counts(env)
    assert before == after
    return {'tests': results, 'passed': len(results), 'before': before, 'after': after,
        'fixtures_rolled_back': True, 'live_provider_called': False,
        'metadata_kind': 'Explicit synthetic TEST fixtures; not real manufacturer approval',
        'canonical_profile_integrated': False}
