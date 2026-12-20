"""Tạo dữ liệu thử grooming lặp lại được, chạy bằng Odoo shell."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from odoo import fields

assert env.cr.dbname in ('petcare_hub', 'petcare_team_demo_20261218'), 'Sai CSDL'
for model in ('petcare.pet', 'petcare.timeslot', 'petcare.service.price'):
    assert model in env, 'Cần cài petcare_profile_ai_bridge trước.'
company = env.company
user = env.ref('base.user_admin').sudo()
pet_name = '[DEMO] Milo'
pet = env['petcare.pet'].sudo().search([('name', '=', pet_name), ('customer_id', '=', user.partner_id.id)], limit=1)
if not pet:
    pet = env['petcare.pet'].sudo().create({'name': pet_name, 'customer_id': user.partner_id.id, 'species': 'dog', 'weight_kg': 8, 'coat_type': 'short', 'note': 'Hồ sơ giả để kiểm thử, không dùng đặt lịch thật.'})
legacy = env['petcare.demo.pet'].sudo().search([('name', '=', pet_name), ('owner_id', '=', user.partner_id.id)], limit=1)
if not legacy:
    env['petcare.demo.pet'].sudo().create({'name': pet_name, 'owner_id': user.partner_id.id, 'species': 'dog', 'weight': 8, 'notes': 'Hồ sơ giả để kiểm thử.'})
today = datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).date()
price_tiers = {
    'PCH-DEMO-BATH': ((0, 5, 180000), (5, 12, 250000), (12, 200, 340000)),
    'PCH-DEMO-TRIM': ((0, 5, 280000), (5, 12, 380000), (12, 200, 490000)),
}
for code, title, price in [('PCH-DEMO-BATH', '[DEMO] Tắm và vệ sinh cơ bản', 180000), ('PCH-DEMO-TRIM', '[DEMO] Cắt tỉa lông', 280000)]:
    products = env['product.template'].sudo().search([('default_code', '=', code)])
    if len(products) > 1:
        raise ValueError('Mã dịch vụ demo bị trùng: ' + code)
    service = products[:1] or env['product.template'].sudo().create({'name': title, 'default_code': code, 'type': 'service', 'list_price': price, 'sale_ok': True, 'website_published': False, 'petcare_duration_minutes': 60, 'taxes_id': [(5, 0, 0)]})
    if service.type != 'service' or service.petcare_duration_minutes != 60:
        raise ValueError('Dịch vụ demo đã có nhưng cấu hình khác: ' + code)
    for species in ('dog', 'cat'):
        domain = [('service_id', '=', service.id), ('currency_id', '=', company.currency_id.id), ('species', '=', species), ('active', '=', True)]
        if not env['petcare.service.price'].sudo().search_count(domain):
            for min_weight, max_weight, tier_price in price_tiers[code]:
                env['petcare.service.price'].sudo().create({'service_id': service.id, 'currency_id': company.currency_id.id, 'species': species, 'min_weight': min_weight, 'max_weight': max_weight, 'price': tier_price, 'effective_from': today})
    for days in range(1, 8):
        day = today + timedelta(days=days)
        for hour in (9, 14):
            start = datetime(day.year, day.month, day.day, hour, tzinfo=ZoneInfo('Asia/Ho_Chi_Minh')).astimezone(ZoneInfo('UTC')).replace(tzinfo=None)
            end = start + timedelta(hours=1)
            if not env['petcare.timeslot'].sudo().search_count([('service_id', '=', service.id), ('start_datetime', '=', start), ('end_datetime', '=', end)]):
                env['petcare.timeslot'].sudo().create({'service_id': service.id, 'start_datetime': start, 'end_datetime': end, 'capacity': 3})
for days in range(1, 8):
    day = today + timedelta(days=days)
    for hour in (9, 14):
        name = 'Lịch thử %s %02d:00' % (day.strftime('%d/%m/%Y'), hour)
        start = datetime(day.year, day.month, day.day, hour, tzinfo=ZoneInfo('Asia/Ho_Chi_Minh')).astimezone(ZoneInfo('UTC')).replace(tzinfo=None)
        if not env['petcare.demo.slot'].sudo().search_count([('name', '=', name)]):
            env['petcare.demo.slot'].sudo().create({'name': name, 'start_at': start, 'capacity': 3})
env.cr.commit()
print('DA_TAO_DU_LIEU_GROOMING_DEMO', today.isoformat())
