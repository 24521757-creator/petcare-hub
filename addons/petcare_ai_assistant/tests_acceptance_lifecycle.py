"""UC-10 product lifecycle checks; call run(env) in Odoo shell."""
from uuid import uuid4
from odoo.exceptions import AccessError, UserError


def run(env):
    results = []

    class RollbackFixtures(Exception):
        pass

    try:
        with env.cr.savepoint():
            products = env['product.template']
            product = products.create({'name': 'UC10 TEST lifecycle', 'type': 'consu',
                                       'is_published': True})
            partner = env['res.partner'].create({'name': 'UC10 TEST partner'})
            env['sale.order'].create({'partner_id': partner.id, 'order_line': [(0, 0, {
                'product_id': product.product_variant_id.id, 'product_uom_qty': 1,
                'price_unit': 1})]})
            for target in (product, product.product_variant_id):
                try:
                    with env.cr.savepoint():
                        target.unlink()
                except UserError:
                    results.append('history_delete_blocked:' + target._name)
                else:
                    raise AssertionError('Deletion with history accepted')
            group_field = 'group_ids' if 'group_ids' in env['res.users']._fields else 'groups_id'
            user = env['res.users'].with_context(no_reset_password=True).create({
                'name': 'UC10 TEST manager', 'login': 'uc10-' + uuid4().hex + '@example.invalid',
                group_field: [(6, 0, [env.ref('base.group_user').id,
                                      env.ref('product.group_product_manager').id])]})
            for field in ('active', 'is_published', 'website_published'):
                try:
                    with env.cr.savepoint():
                        product.with_user(user).write({field: False})
                except AccessError:
                    results.append('non_admin_blocked:' + field)
                else:
                    raise AssertionError('Non-admin state change accepted')
            product.action_archive()
            assert not product.active and not product.is_published
            product.action_unarchive()
            assert product.active and not product.is_published
            results.append('archive_restore_unpublished')
            clean = products.create({'name': 'UC10 TEST clean', 'type': 'consu'})
            clean.unlink()
            results.append('clean_product_delete_allowed')
            raise RollbackFixtures()
    except RollbackFixtures:
        pass
    return {'checks': results, 'fixtures_rolled_back': True}
