from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PetcareTimeSlot(models.Model):
    _name = "petcare.timeslot"
    _description = "Khung giờ grooming"
    _order = "start_datetime"

    service_id = fields.Many2one(
        "product.template",
        string="Dịch vụ",
        required=True,
        ondelete="restrict",
        domain=[("type", "=", "service")],
    )
    start_datetime = fields.Datetime(string="Bắt đầu", required=True)
    end_datetime = fields.Datetime(string="Kết thúc", required=True)
    capacity = fields.Integer(string="Sức chứa", required=True, default=1)
    active = fields.Boolean(default=True)

    booking_ids = fields.One2many("petcare.booking", "timeslot_id")
    booked_count = fields.Integer(compute="_compute_availability")
    remaining_capacity = fields.Integer(compute="_compute_availability")
    is_available = fields.Boolean(compute="_compute_availability")

    _unique_slot = models.Constraint(
        "UNIQUE(service_id, start_datetime, end_datetime)",
        "Khung giờ của dịch vụ đã tồn tại.",
    )
    _positive_capacity = models.Constraint(
        "CHECK(capacity > 0)",
        "Sức chứa phải lớn hơn 0.",
    )
    _valid_period = models.Constraint(
        "CHECK(start_datetime < end_datetime)",
        "Giờ kết thúc phải sau giờ bắt đầu.",
    )

    @api.constrains("service_id", "start_datetime", "end_datetime")
    def _check_service_duration(self):
        for slot in self:
            if slot.service_id.type != "service":
                raise ValidationError("Khung giờ phải gắn với sản phẩm dịch vụ.")

            minutes = slot.service_id.petcare_duration_minutes
            if minutes <= 0:
                raise ValidationError("Dịch vụ grooming phải có thời lượng lớn hơn 0.")

            if (
                slot.start_datetime
                and slot.end_datetime
                and (slot.end_datetime - slot.start_datetime).total_seconds() < minutes * 60
            ):
                raise ValidationError("Khung giờ ngắn hơn thời lượng dịch vụ.")

    @api.depends("booking_ids.state", "capacity", "active")
    def _compute_availability(self):
        occupying_states = {
            "pending", "confirmed", "in_progress", "completed",
        }
        for slot in self:
            slot.booked_count = sum(
                1 for booking in slot.booking_ids
                if booking.state in occupying_states
            )
            slot.remaining_capacity = max(
                slot.capacity - slot.booked_count, 0
            )
            slot.is_available = (
                slot.active and slot.remaining_capacity > 0
            )
    def write(self, vals):
        protected_fields = {
            "service_id", "start_datetime", "end_datetime",
        }
        for slot in self:
            if protected_fields.intersection(vals) and slot.booking_ids:
                raise ValidationError(
                    "Không thể đổi dịch vụ hoặc giờ của khung đã có lịch hẹn."
                )
            if "capacity" in vals and vals["capacity"] < slot.booked_count:
                raise ValidationError(
                    "Sức chứa không được nhỏ hơn số chỗ đã đặt."
                )
        return super().write(vals)