from odoo import fields, models


BOOKING_STATES = [
    ("pending", "Chờ xác nhận"),
    ("confirmed", "Chờ thanh toán"),
    ("in_progress", "Đang thực hiện"),
    ("completed", "Hoàn thành"),
    ("cancelled", "Đã hủy"),
    ("rejected", "Bị từ chối"),
]


class PetcareBookingHistory(models.Model):
    _name = "petcare.booking.history"
    _description = "Lịch sử trạng thái lịch hẹn"

    booking_id = fields.Many2one(
        "petcare.booking", required=True, ondelete="restrict"
    )
    changed_by_id = fields.Many2one(
        "res.users", required=True,
        default=lambda self: self.env.user,
        ondelete="restrict",
    )
    from_state = fields.Selection(BOOKING_STATES)
    to_state = fields.Selection(BOOKING_STATES, required=True)
    changed_at = fields.Datetime(required=True, default=fields.Datetime.now)
    note = fields.Text()