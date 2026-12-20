from odoo import http, _
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.http import request


class WebsiteAssistant(http.Controller):
    @http.route('/petcare/assistant', type='http', auth='public', website=True,
                methods=['GET', 'POST'], csrf=True)
    def assistant(self, pet_id=None, **kwargs):
        user = request.env.user
        values = {'pets': [], 'result': None, 'error': None, 'selected_id': None,
                  'is_guest': user._is_public()}
        if user._is_public():
            return request.render('petcare_profile_ai_bridge.website_assistant_panel', values)
        pets = request.env['petcare.pet'].search([
            ('customer_id', '=', user.partner_id.id), ('active', '=', True)])
        values['pets'] = pets
        if request.httprequest.method == 'POST':
            try:
                selected_id = int(pet_id or 0)
                pet = pets.filtered(lambda record: record.id == selected_id)
                if not pet:
                    raise AccessError(_('Không tìm thấy hồ sơ thú cưng của bạn.'))
                values['selected_id'] = selected_id
                # Ownership is checked without sudo before using the internal engine.
                company = request.website.company_id
                wizard = request.env['petcare.profile.ai.advice'].sudo().with_company(company).with_context(
                    allowed_company_ids=[company.id]).create({'pet_id': pet.id, 'company_id': company.id})
                wizard.action_generate()
                products = wizard.product_ids.filtered(
                    lambda p: p.active and p.sale_ok and p.website_published
                    and (not p.website_id or p.website_id == request.website))
                values['result'] = {'status': wizard.status, 'advice': wizard.advice,
                                    'detail': wizard.detail, 'products': products}
                if not products:
                    # These are category browsing suggestions, not verified matches.
                    category_name = {'cat': 'Mèo', 'dog': 'Chó'}.get(pet.species)
                    category = request.env['product.public.category'].search(
                        [('name', '=', category_name), ('parent_id', '=', False)], limit=1)
                    if category:
                        domain = request.website.sale_product_domain() + [
                            ('public_categ_ids', 'child_of', category.id)]
                        browse_products = request.env['product.template'].search(domain, limit=3)
                        if browse_products:
                            values['result'] = {'status': 'browse', 'products': browse_products,
                                                'advice': '', 'detail': ''}
            except (ValueError, AccessError, UserError, ValidationError):
                values['error'] = _('Không thể lấy gợi ý. Hãy kiểm tra hồ sơ thú cưng và thử lại.')
        response = request.render('petcare_profile_ai_bridge.website_assistant_panel', values)
        response.headers['Cache-Control'] = 'no-store'
        return response
