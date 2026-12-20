"""Split the four original demo grooming prices into three weight tiers.

Run with Odoo shell on the intended demo database. Existing custom prices are
left untouched; unexpected rules cause an error before the transaction commits.
"""

assert env.cr.dbname in ('petcare_hub', 'petcare_team_demo_20261218'), 'Wrong database'

Price = env['petcare.service.price'].sudo()
Product = env['product.template'].sudo()
currency = env.company.currency_id
tiers = {
    'PCH-DEMO-BATH': ((0, 5, 180000), (5, 12, 250000), (12, 200, 340000)),
    'PCH-DEMO-TRIM': ((0, 5, 280000), (5, 12, 380000), (12, 200, 490000)),
}

for code, expected in tiers.items():
    services = Product.search([('default_code', '=', code)])
    if len(services) != 1:
        raise ValueError(f'Expected one demo service for {code}, got {len(services)}')
    service = services[0]
    for species in ('dog', 'cat'):
        rules = Price.search([
            ('service_id', '=', service.id),
            ('currency_id', '=', currency.id),
            ('species', '=', species),
            ('active', '=', True),
        ])
        ranges = sorted((rule.min_weight, rule.max_weight) for rule in rules)
        expected_ranges = [(low, high) for low, high, _ in expected]
        if ranges == expected_ranges and all(not rule.coat_type for rule in rules):
            continue
        if len(rules) != 1:
            raise ValueError(f'Unexpected price rules for {code}/{species}: {ranges}')
        original = rules[0]
        if (
            original.coat_type or original.min_weight != 0
            or original.max_weight != 200 or original.price != expected[0][2]
            or original.effective_to
        ):
            raise ValueError(f'Original price rule changed for {code}/{species}')
        original.write({'max_weight': 5})
        for low, high, amount in expected[1:]:
            Price.create({
                'service_id': service.id,
                'currency_id': currency.id,
                'species': species,
                'min_weight': low,
                'max_weight': high,
                'price': amount,
                'effective_from': original.effective_from,
            })

env.cr.commit()
print('GROOMING_PRICE_TIERS_READY')
