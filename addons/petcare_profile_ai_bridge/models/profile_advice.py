from odoo import fields, models
from odoo.addons.petcare_ai_assistant.models.assistant import check_advice_access


class PetProfile(models.Model):
    _inherit = 'petcare.pet'

    # The existing recommendation engine reads these names from its demo
    # model. These are read-only aliases of the authoritative profile fields.
    weight = fields.Float(related='weight_kg', readonly=True)
    pc_ai_coat = fields.Selection(related='coat_type', readonly=True)
    pc_ai_scratch_preference = fields.Selection(
        [('horizontal', 'Thích cào ngang'), ('vertical', 'Thích cào đứng')],
        string='Sở thích đã lưu', copy=False,
    )

    def action_pc_profile_advice(self):
        self.ensure_one()
        check_advice_access(self.env)
        self.check_access('read')
        wizard = self.env['petcare.profile.ai.advice'].create({'pet_id': self.id})
        wizard.action_generate()
        return {
            'type': 'ir.actions.act_window',
            'name': 'Trợ lý gợi ý — UC-10',
            'res_model': wizard._name,
            'res_id': wizard.id,
            'view_mode': 'form',
            'view_id': self.env.ref('petcare_profile_ai_bridge.profile_advice_form').id,
            'target': 'new',
        }


class ProfileAdvice(models.TransientModel):
    _name = 'petcare.profile.ai.advice'
    _inherit = 'petcare.ai.advice'
    _description = 'Gợi ý từ hồ sơ thú cưng chuẩn'

    pet_id = fields.Many2one('petcare.pet', string='Hồ sơ thú cưng', required=True, readonly=True)
    product_ids = fields.Many2many(
        'product.template', 'petcare_profile_ai_advice_product_rel',
        'advice_id', 'product_id', string='Tối đa 3 sản phẩm', readonly=True,
    )
