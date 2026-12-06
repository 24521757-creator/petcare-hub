"""Run inside Odoo shell; fixture tests roll back and never call a live API."""
import hashlib
import json
from unittest.mock import patch


def snapshot(env):
    products = env['product.template'].with_context(active_test=False).search([]).read(
        ['name', 'list_price', 'sale_ok', 'active', 'website_published'])
    orders = env['sale.order'].search([]).read(
        ['name', 'state', 'amount_total', 'partner_id', 'order_line'])
    quants = env['stock.quant'].search([]).read(
        ['product_id', 'location_id', 'quantity', 'reserved_quantity'])
    return {
        'products': len(products), 'orders': len(orders),
        'demo_pets': env['petcare.demo.pet'].with_context(active_test=False).search_count([]),
        'business_fields_sha256': hashlib.sha256(
            json.dumps([products, orders, quants], sort_keys=True, default=str).encode()
        ).hexdigest(),
    }


def main(env):
    from odoo.addons.petcare_ai_assistant.tests_acceptance import run as acceptance
    from odoo.addons.petcare_ai_assistant.tests_gemini import run as gemini_mock
    before = snapshot(env)
    try:
        # Inner mocks in the handed-over tests replace this guard. Any unexpected
        # real request fails instead of spending API quota.
        with patch('requests.post', side_effect=AssertionError('Live API disabled')):
            result = {'acceptance': acceptance(env), 'gemini_mock': gemini_mock(env)}
    finally:
        env.cr.rollback()
        env.invalidate_all()
    after = snapshot(env)
    assert before == after, 'Business fields changed after fixture rollback'
    module = env['ir.module.module'].sudo().search(
        [('name', '=', 'petcare_ai_assistant')], limit=1)
    result.update({
        'module_state': module.state, 'installed_version': module.installed_version,
        'before': before, 'after': after, 'business_fields_unchanged': True,
        'live_provider_called': False, 'canonical_profile_integrated': False,
        'note': 'Fingerprint covers listed product/order/stock fields, not the entire DB.',
    })
    print('TR11_RESULT=' + json.dumps(result, ensure_ascii=False))


if 'env' in globals():
    main(env)
