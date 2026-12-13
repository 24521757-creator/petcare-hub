import math
from odoo import api, fields, models, _
from odoo.exceptions import ValidationError, AccessError, UserError


class PetcarePet(models.Model):
    _name = "petcare.pet"
    _description = "Ho so thu cung"
    _order = "name, id"

    name = fields.Char(string="Tên thú cưng", required=True)
    customer_id = fields.Many2one(
        "res.partner",
        string="Chủ sở hữu",
        required=True,
        index=True,
        ondelete="restrict",
        default=lambda self: self.env.user.partner_id,
    )
    species = fields.Selection(
        [("dog", "Chó"), ("cat", "Mèo")],
        string="Loài",
        required=True,
    )
    breed = fields.Char(string="Giống")
    gender = fields.Selection(
        [("male", "Đực"), ("female", "Cái")],
        string="Giới tính",
    )
    birth_date = fields.Date(string="Ngày sinh")
    weight_kg = fields.Float(
        string="Cân nặng (kg)",
        digits=(8, 2),
        required=True,
    )
    coat_type = fields.Selection(
        [
            ("short", "Lông ngắn"),
            ("long", "Lông dài"),
            ("curly", "Lông xoăn"),
            ("hairless", "Không lông"),
        ],
        string="Loại lông",
    )
    note = fields.Text(string="Ghi chú")
    active = fields.Boolean(default=True)
    image_1920 = fields.Image(string="Ảnh thú cưng")

    @api.constrains("name", "weight_kg", "birth_date")
    def _check_pet_data(self):
        for pet in self:
            if not pet.name or not pet.name.strip():
                raise ValidationError(_("Tên thú cưng không được để trống."))
            if not math.isfinite(pet.weight_kg) or pet.weight_kg <= 0:
                raise ValidationError(_("Cân nặng phải lớn hơn 0."))
            if pet.birth_date and pet.birth_date > fields.Date.context_today(pet):
                raise ValidationError(_("Ngày sinh không được ở tương lai."))

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.user.has_group("base.group_portal"):
            for vals in vals_list:
                owner = vals.get("customer_id", self.env.user.partner_id.id)
                if owner != self.env.user.partner_id.id:
                    raise AccessError(_("Không thể tạo hồ sơ cho người khác."))
                vals["customer_id"] = self.env.user.partner_id.id
        return super().create(vals_list)

    def write(self, vals):
        if "customer_id" in vals:
            if self.env.user.has_group("base.group_portal"):
                raise AccessError(_("Không thể thay đổi chủ sở hữu."))
            if "petcare.booking" in self.env:
                for pet in self:
                    if vals["customer_id"] != pet.customer_id.id:
                        booking = self.env["petcare.booking"].sudo().search_count(
                            [("pet_id", "=", pet.id)]
                        )
                        if booking:
                            raise UserError(
                                _("Không thể đổi chủ sở hữu khi đã có lịch hẹn.")
                            )
        return super().write(vals)