from collections import Counter
from odoo import api, fields, models
from odoo.exceptions import UserError
from datetime import timedelta


class PetcareBooking(models.Model):
    _name = "petcare.booking"
    _description = "Lịch hẹn grooming"

    name = fields.Char(string="Mã lịch hẹn", required=True, copy=False)
    pet_id = fields.Many2one(
        "petcare.pet", string="Thú cưng", required=True, ondelete="restrict"
    )
    timeslot_id = fields.Many2one(
        "petcare.timeslot", string="Khung giờ", required=True, ondelete="restrict"
    )
    staff_id = fields.Many2one("res.users", string="Nhân viên", ondelete="set null")
    sale_order_id = fields.Many2one(
        "sale.order", string="Đơn bán hàng", ondelete="set null", copy=False
    )
    state = fields.Selection(
    [
        ("pending", "Chờ xác nhận"),
        ("confirmed", "Chờ thanh toán"),
        ("in_progress", "Đang thực hiện"),
        ("completed", "Hoàn thành"),
        ("cancelled", "Đã hủy"),
        ("rejected", "Bị từ chối"),
    ],
        string="Trạng thái",
        required=True,
        default="pending",
        copy=False,
    )
    note = fields.Text(string="Ghi chú")
    cancel_reason = fields.Text(string="Lý do hủy hoặc từ chối")
    confirmed_at = fields.Datetime(string="Thời điểm xác nhận")
    started_at = fields.Datetime(string="Thời điểm bắt đầu")
    completed_at = fields.Datetime(string="Thời điểm hoàn thành")
    cancelled_at = fields.Datetime(string="Thời điểm hủy")
    expires_at = fields.Datetime(string="Hết hạn giữ chỗ")

    customer_id = fields.Many2one(
        "res.partner", related="pet_id.customer_id",
        string="Khách hàng", readonly=True, store=False,
    )
    service_id = fields.Many2one(
        "product.template", related="timeslot_id.service_id",
        string="Dịch vụ", readonly=True, store=False,
    )
    currency_id = fields.Many2one(
        "res.currency", string="Tiền tệ", required=True,
        default=lambda self: self.env.company.currency_id,
    )
    booked_price = fields.Monetary(
        string="Giá tại thời điểm đặt",
        currency_field="currency_id",
        required=True,
    )

    _unique_name = models.Constraint(
        "UNIQUE(name)", "Mã lịch hẹn đã tồn tại."
    )
    _unique_sale_order = models.Constraint(
        "UNIQUE(sale_order_id)", "Đơn bán hàng đã gắn với lịch hẹn khác."
    )
    _nonnegative_booked_price = models.Constraint(
        "CHECK(booked_price >= 0)",
        "Giá đã chốt không được âm.",
    )

    def _check_capacity_and_lock(self, vals_list):
        if not all(vals.get("timeslot_id") for vals in vals_list):
            raise UserError("Chưa chọn khung giờ.")

        requested = Counter(vals["timeslot_id"] for vals in vals_list)
        for slot_id in sorted(requested):
            self.env.cr.execute(
                "UPDATE petcare_timeslot SET write_date = write_date "
                "WHERE id = %s RETURNING id",
                [slot_id],
            )
            if not self.env.cr.fetchone():
                raise UserError("Khung giờ không tồn tại.")

            slot = self.env["petcare.timeslot"].browse(slot_id)
            if not slot.active:
                raise UserError("Khung giờ đã ngừng nhận lịch.")
            if slot.start_datetime <= fields.Datetime.now():
                raise UserError("Không thể đặt lịch vào khung giờ đã bắt đầu.")
            pet_ids = [
                vals.get("pet_id")
                for vals in vals_list
                if vals["timeslot_id"] == slot_id
            ]
            if not all(pet_ids):
                raise UserError("Chưa chọn thú cưng.")
            if len(pet_ids) != len(set(pet_ids)):
                raise UserError("Thú cưng bị đặt trùng khung giờ.")

            existing = self.search_count([
                ("timeslot_id", "=", slot_id),
                ("pet_id", "in", pet_ids),
                ("state", "in", [
                    "pending", "confirmed", "in_progress", "completed",
                ]),
            ])
            if existing:
                raise UserError("Thú cưng đã có lịch ở khung giờ này.")
            reserved = self.search_count([
                ("timeslot_id", "=", slot_id),
                ("state", "in", [
                    "pending", "confirmed", "in_progress", "completed",
                ]),
            ])
            if reserved + requested[slot_id] > slot.capacity:
                raise UserError("Khung giờ đã hết chỗ.")

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get("name"):
                code = self.env["ir.sequence"].next_by_code("petcare.booking")
                if not code:
                    raise UserError("Chưa cấu hình mã lịch hẹn.")
                vals["name"] = code
            vals["state"] = "pending"
        self._check_capacity_and_lock(vals_list)
        currency = self.env.company.currency_id
        on_date = fields.Date.context_today(self)
        for vals in vals_list:
            pet = self.env["petcare.pet"].browse(vals.get("pet_id")).exists()
            if not pet or not pet.active:
                raise UserError("Thú cưng không tồn tại hoặc đã ngừng sử dụng.")

            slot = self.env["petcare.timeslot"].browse(vals["timeslot_id"])
            rule = self.env["petcare.service.price"]._get_applicable_rule(
                slot.service_id, pet, currency, on_date
            )
            vals["currency_id"] = currency.id
            vals["booked_price"] = rule.price
        bookings = super().create(vals_list)
        for booking in bookings:
            booking.expires_at = booking.create_date + timedelta(minutes=15)
            self.env["petcare.booking.history"].create({
                "booking_id": booking.id,
                "to_state": "pending",
            })
        return bookings
    def action_confirm(self):
        now = fields.Datetime.now()
        for booking in self:
            if booking.state != "pending":
                raise UserError("Chỉ có thể xác nhận lịch đang chờ.")
            if not booking.expires_at or booking.expires_at <= now:
                raise UserError("Lịch đã hết thời gian chờ xác nhận.")
            order = booking._create_sale_order()
            booking.write({
                "state": "confirmed",
                "sale_order_id": order.id,
                "staff_id": self.env.user.id,
                "confirmed_at": now,
                "expires_at": now + timedelta(minutes=15),
            })
            self.env["petcare.booking.history"].create({
                "booking_id": booking.id,
                "from_state": "pending",
                "to_state": "confirmed",
            })
    def action_reject(self):
       
        for booking in self:
            if booking.state != "pending":
                raise UserError("Chỉ có thể từ chối lịch đang chờ.")
            if not (booking.cancel_reason or "").strip():
                raise UserError("Cần nhập lý do từ chối.")

            booking.write({
                "state": "rejected",
                "staff_id": self.env.user.id,
                "expires_at": False,
            })
            self.env["petcare.booking.history"].create({
                "booking_id": booking.id,
                "from_state": "pending",
                "to_state": "rejected",
                "note": booking.cancel_reason,
            })
    @api.model
    def _cron_expire_pending(self):
        now = fields.Datetime.now()
        expired = self.search([
            ("state", "=", "pending"),
            ("expires_at", "<=", now),
        ])
        for booking in expired:
            if booking.state != "pending" or booking.expires_at > now:
                continue
            booking.write({
                "state": "cancelled",
                "cancel_reason": "Hết hạn chờ nhân viên xác nhận.",
                "cancelled_at": now,
                "expires_at": False,
            })
            self.env["petcare.booking.history"].create({
                "booking_id": booking.id,
                "from_state": "pending",
                "to_state": "cancelled",
                "note": booking.cancel_reason,
            })
    def _create_sale_order(self):
        self.ensure_one()
        if self.sale_order_id:
            raise UserError("Lịch hẹn đã có đơn bán hàng.")

        product = self.service_id.product_variant_id
        if not product or product.type != "service":
            raise UserError("Gói grooming chưa có sản phẩm dịch vụ hợp lệ.")

        order = self.env["sale.order"].create({
            "partner_id": self.customer_id.id,
            "order_line": [(0, 0, {
                "product_id": product.id,
                "product_uom_qty": 1,
                "price_unit": self.booked_price,
            })],
        })
        if order.currency_id != self.currency_id:
            raise UserError("Tiền tệ của đơn hàng không khớp lịch hẹn.")
        if self.currency_id.compare_amounts(
            order.amount_total, self.booked_price
        ):
            raise UserError("Tổng tiền đơn hàng không khớp giá đã chốt.")

        return order