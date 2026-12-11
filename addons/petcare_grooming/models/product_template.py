from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    petcare_duration_minutes = fields.Integer(
        string="Thời lượng grooming (phút)",
    )