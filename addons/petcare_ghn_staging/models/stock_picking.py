import json
import os

import requests

from odoo import _, fields, models
from odoo.exceptions import AccessError, UserError


GHN_STAGING_CREATE = "https://dev-online-gateway.ghn.vn/shiip/public-api/v2/shipping-order/create"
GHN_ERROR_MESSAGES = {
    "CLIENT_NOT_OWNER_OF_SHOP": "Token GHN thử nghiệm không có quyền trên ShopId đã cấu hình.",
    "PHONE_INVALID": "GHN từ chối số liên hệ của kiện thử. Kiểm tra số gửi và số nhận mẫu.",
    "ROUTE_NOT_FOUND_SERVICE": "GHN thử nghiệm chưa hỗ trợ tuyến giữa hai địa chỉ mẫu đã cấu hình.",
    "SERVICE_NOT_FOUND_CONFIG_FEE": "GHN thử nghiệm chưa có cấu hình phí cho tuyến này.",
}


class StockPicking(models.Model):
    _inherit = "stock.picking"

    ghn_staging_order_code = fields.Char("Mã GHN thử nghiệm", copy=False, readonly=True)

    def _ghn_staging_payload(self):
        config_error = _("Cần cấu hình PETCARE_GHN_TEST_SHIPMENT trong Environment của Render.")
        try:
            demo = json.loads(os.environ.get("PETCARE_GHN_TEST_SHIPMENT", ""))
        except ValueError as exc:
            raise UserError(config_error) from exc
        if not isinstance(demo, dict):
            raise UserError(config_error)

        address_fields = ("to_name", "to_phone", "to_address", "to_ward_name", "to_province_name")
        if any(not isinstance(demo.get(key), str) or not demo[key].strip() for key in address_fields):
            raise UserError(_("Cần điền tên, số liên hệ thử nghiệm, địa chỉ, phường/xã và tỉnh/thành thử nghiệm."))
        limits = {"weight": 19999, "length": 200, "width": 200, "height": 200}
        if any(type(demo.get(key)) is not int or not 1 <= demo[key] <= maximum
               for key, maximum in limits.items()):
            raise UserError(_("Kiện thử phải dưới 20 kg và có kích thước từ 1 đến 200 cm."))

        sender_fields = ("name", "phone", "address", "ward_name", "district_name", "province_name")
        sender = demo.get("sender")
        sender_payload = {}
        if sender is not None:
            if not isinstance(sender, dict) or any(
                not isinstance(sender.get(key), str) or not sender[key].strip() for key in sender_fields
            ):
                raise UserError(_("Địa chỉ gửi thử cần đủ tên, số liên hệ, địa chỉ, phường, quận và tỉnh/thành."))
            sender_payload = {
                f"{prefix}_{key}": sender[key].strip()
                for prefix in ("from", "return")
                for key in sender_fields
            }

        db_uuid = self.env["ir.config_parameter"].sudo().get_param("database.uuid")
        if not db_uuid:
            raise UserError(_("Không xác định được mã cơ sở dữ liệu để chống tạo trùng vận đơn."))
        return {
            **{key: demo[key].strip() for key in address_fields},
            **{key: demo[key] for key in limits},
            **sender_payload,
            "is_new_to_address": True,
            "client_order_code": f"PCH-TEST-{db_uuid[:12]}-{self.id}",
            "content": _("Kiện demo PetCare Hub – %s", self.name),
            "service_type_id": 2,
            "payment_type_id": 1,
            "cod_amount": 0,
            "required_note": "KHONGCHOXEMHANG",
        }

    def _ghn_staging_request(self, payload):
        token = os.environ.get("PETCARE_GHN_TOKEN", "").strip()
        shop_id = os.environ.get("PETCARE_GHN_SHOP_ID", "").strip()
        if not token or not shop_id.isascii() or not shop_id.isdecimal() or not int(shop_id):
            raise UserError(_("Cần cấu hình Token và ShopId của GHN thử nghiệm trong Render."))
        try:
            response = requests.post(
                GHN_STAGING_CREATE,
                headers={"Token": token, "ShopId": shop_id},
                json=payload,
                timeout=(5, 15),
                allow_redirects=False,
            )
        except requests.RequestException as exc:
            raise UserError(_("Không nhận được phản hồi GHN. Có thể thử lại trên cùng phiếu.")) from exc
        if response.status_code in (401, 403):
            raise UserError(_("GHN từ chối xác thực. Kiểm tra Token, ShopId và quyền của shop thử."))
        try:
            result = response.json()
        except ValueError:
            result = None
        if not response.ok or response.is_redirect:
            error_code = result.get("code_message") if isinstance(result, dict) else None
            if isinstance(error_code, str) and error_code in GHN_ERROR_MESSAGES:
                raise UserError(_(GHN_ERROR_MESSAGES[error_code]))
            raise UserError(_("GHN từ chối kiện thử (HTTP %s). Kiểm tra địa chỉ và cấu hình shop.", response.status_code))
        if not isinstance(result, dict):
            raise UserError(_("GHN trả về phản hồi không hợp lệ. Có thể thử lại trên cùng phiếu."))
        if result.get("code") == 200 and isinstance(result.get("data"), dict):
            code = result["data"].get("order_code")
            if isinstance(code, str) and code.strip() and len(code.strip()) <= 64:
                return code.strip()
        raise UserError(_("GHN chưa trả về mã vận đơn. Kiểm tra dữ liệu thử và cấu hình shop."))

    def ghn_staging_create(self):
        """Create a test shipment and return the tracking number through Odoo RPC."""
        self.ensure_one()
        if not self.env.user.has_group("stock.group_stock_manager"):
            raise AccessError(_("Chỉ quản lý Tồn kho mới được tạo vận đơn GHN thử nghiệm."))
        self.check_access("write")
        self.env.cr.execute("SELECT id FROM stock_picking WHERE id = %s FOR UPDATE", (self.id,))
        self.invalidate_recordset(["state", "carrier_tracking_ref", "ghn_staging_order_code"])
        if self.picking_type_code != "outgoing" or self.state not in ("assigned", "done"):
            raise UserError(_("Chọn phiếu xuất ở trạng thái Sẵn sàng hoặc Hoàn tất."))
        if self.carrier_tracking_ref and self.carrier_tracking_ref != self.ghn_staging_order_code:
            raise UserError(_("Phiếu đã có mã theo dõi khác. Hãy dùng một phiếu thử mới."))
        code = self.ghn_staging_order_code
        if not code:
            code = self._ghn_staging_request(self._ghn_staging_payload())
        if self.carrier_tracking_ref != code or self.ghn_staging_order_code != code:
            self.write({"carrier_tracking_ref": code, "ghn_staging_order_code": code})
        return {"name": self.name, "carrier_tracking_ref": code, "environment": "staging"}

    def action_ghn_staging_create(self):
        result = self.ghn_staging_create()
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": _("Đã lưu mã GHN thử nghiệm"),
                "message": result["carrier_tracking_ref"],
                "type": "success",
                "next": {"type": "ir.actions.client", "tag": "reload"},
            },
        }
