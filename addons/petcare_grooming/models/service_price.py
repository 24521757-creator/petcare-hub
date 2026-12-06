from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PetcareServicePrice(models.Model):
    _name = "petcare.service.price"
    _description = "Bảng giá grooming"

    service_id = fields.Many2one(
        "product.template", required=True, ondelete="restrict",
        domain=[("type", "=", "service")],
    )
    currency_id = fields.Many2one("res.currency", required=True)
    species = fields.Selection(
        [("dog", "Chó"), ("cat", "Mèo")], required=True,
    )
    coat_type = fields.Selection(
        [("short", "Lông ngắn"), ("long", "Lông dài"), ("curly", "Lông xoăn")],
    )
    min_weight = fields.Float(string="Cân nặng từ (kg)", required=True)
    max_weight = fields.Float(string="Cân nặng dưới (kg)", required=True)
    price = fields.Monetary(currency_field="currency_id", required=True)
    effective_from = fields.Date(string="Hiệu lực từ", required=True)
    effective_to = fields.Date(string="Hiệu lực đến")
    active = fields.Boolean(default=True)

    _valid_weight = models.Constraint(
        "CHECK(min_weight >= 0 AND min_weight < max_weight)",
        "Khoảng cân nặng không hợp lệ.",
    )
    _valid_price = models.Constraint(
        "CHECK(price >= 0)",
        "Giá không được âm.",
    )
    _valid_dates = models.Constraint(
        "CHECK(effective_to IS NULL OR effective_to > effective_from)",
        "Ngày kết thúc phải sau ngày bắt đầu.",
    )

    def _lock_services(self, service_ids):
        for service_id in sorted(service_ids):
            self.env.cr.execute(
                "UPDATE product_template SET write_date = write_date WHERE id = %s",
                [service_id],
            )

    @api.model_create_multi
    def create(self, vals_list):
        service_ids = {
            vals["service_id"]
            for vals in vals_list
            if vals.get("service_id")
        }
        self._lock_services(service_ids)
        return super().create(vals_list)

    def write(self, vals):
        service_ids = set(self.mapped("service_id").ids)
        if vals.get("service_id"):
            service_ids.add(vals["service_id"])
        self._lock_services(service_ids)
        return super().write(vals)

    @api.constrains("service_id")
    def _check_service_type(self):
        for rule in self:
            if rule.service_id.type != "service":
                raise ValidationError("Bảng giá phải gắn với sản phẩm dịch vụ.")
    
    @api.constrains(
        "service_id", "currency_id", "species", "coat_type",
        "min_weight", "max_weight", "effective_from", "effective_to", "active",
    )
    def _check_no_overlap(self):
        for rule in self.filtered("active"):
            candidates = self.search([
                ("id", "!=", rule.id),
                ("active", "=", True),
                ("service_id", "=", rule.service_id.id),
                ("currency_id", "=", rule.currency_id.id),
                ("species", "=", rule.species),
                ("min_weight", "<", rule.max_weight),
                ("max_weight", ">", rule.min_weight),
            ])

            for other in candidates:
                coat_overlaps = (
                    not rule.coat_type
                    or not other.coat_type
                    or rule.coat_type == other.coat_type
                )
                dates_overlap = (
                    (not rule.effective_to or other.effective_from < rule.effective_to)
                    and (not other.effective_to or rule.effective_from < other.effective_to)
                )
                if coat_overlaps and dates_overlap:
                    raise ValidationError(
                        "Quy tắc giá chồng lấn với một quy tắc đang có hiệu lực."
                    )
    @api.model
    def _get_applicable_rule(self, service, pet, currency, on_date):
        if pet.weight_kg <= 0:
            raise ValidationError("Cần nhập cân nặng thú cưng trước khi đặt lịch.")

        rules = self.search([
            ("active", "=", True),
            ("service_id", "=", service.id),
            ("currency_id", "=", currency.id),
            ("species", "=", pet.species),
            ("min_weight", "<=", pet.weight_kg),
            ("max_weight", ">", pet.weight_kg),
            ("effective_from", "<=", on_date),
            "|",
            ("effective_to", "=", False),
            ("effective_to", ">", on_date),
        ])
        matches = rules.filtered(
            lambda rule: not rule.coat_type or rule.coat_type == pet.coat_type
        )
        if not matches:
            raise ValidationError("Dịch vụ chưa có giá phù hợp với thú cưng.")
        if len(matches) > 1:
            raise ValidationError("Có nhiều quy tắc giá cùng áp dụng.")
        return matches