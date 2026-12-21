import base64
import binascii
import csv
import io
import math
from urllib.parse import urlencode

from psycopg2.errors import LockNotAvailable

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError
from odoo.tools.float_utils import float_compare, float_round


TEMPLATE_COLUMNS = ("product_id", "sku", "product_name", "odoo_qty", "counted_qty")
REQUIRED_COLUMNS = {"product_id", "sku", "odoo_qty", "counted_qty"}
WAREHOUSE_LOCK_NAMESPACE = 148619
MAX_CSV_BYTES = 2 * 1024 * 1024


def csv_text(value):
    value = value or ""
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\n", "\r")):
        return "'" + value
    return value


class StockCount(models.Model):
    _name = "petcare.stock.count"
    _description = "Đợt kiểm kê CSV"
    _order = "id desc"
    _check_company_auto = True

    name = fields.Char(required=True, default=lambda self: _("Kiểm kê kho %s", fields.Date.context_today(self)))
    warehouse_id = fields.Many2one(
        "stock.warehouse", required=True, check_company=True,
        default=lambda self: self.env["stock.warehouse"].search(
            [("company_id", "=", self.env.company.id), ("code", "=", "WH")], limit=1
        ),
    )
    company_id = fields.Many2one(related="warehouse_id.company_id", store=True)
    location_id = fields.Many2one(related="warehouse_id.lot_stock_id")
    count_file = fields.Binary(string="File kiểm kê CSV", attachment=False, copy=False)
    count_filename = fields.Char(copy=False)
    template_file = fields.Binary(attachment=False, readonly=True, copy=False)
    state = fields.Selection(
        [("draft", "Nháp"), ("ready", "Chờ lịch"), ("applied", "Đã áp dụng")],
        default="draft", required=True, readonly=True, copy=False, index=True,
    )
    applied_at = fields.Datetime(string="Thời điểm áp dụng", readonly=True, copy=False)
    updated_count = fields.Integer(string="Sản phẩm đã điều chỉnh", readonly=True, copy=False)

    @api.model_create_multi
    def create(self, vals_list):
        protected = {"state", "applied_at", "updated_count"}
        if any("default_" + key in self.env.context for key in protected):
            raise UserError(_("Tạo đợt kiểm kê ở trạng thái nháp trước."))
        for vals in vals_list:
            if protected.intersection(vals):
                raise UserError(_("Tạo đợt kiểm kê ở trạng thái nháp trước."))
        return super().create(vals_list)

    def write(self, vals):
        if {"state", "applied_at", "updated_count"}.intersection(vals):
            raise UserError(_("Dùng các nút trên đợt kiểm kê để thay đổi trạng thái."))
        if {"warehouse_id", "count_file", "count_filename"}.intersection(vals):
            for batch in self:
                batch._lock_batch()
                if batch.state != "draft":
                    raise UserError(_("Chỉ được thay file ở trạng thái Nháp."))
        return super().write(vals)

    def _require_manager(self):
        if not self.env.user.has_group("stock.group_stock_manager"):
            raise AccessError(_("Chỉ quản lý Tồn kho mới được xử lý đợt kiểm kê CSV."))

    def _lock_batch(self):
        self.ensure_one()
        self.check_access("write")
        self.env.cr.execute("SELECT id FROM petcare_stock_count WHERE id = %s FOR UPDATE", (self.id,))
        self.invalidate_recordset(["state", "warehouse_id", "count_file"])

    @api.model
    def _lock_warehouse(self, warehouse):
        self.env.cr.execute("SELECT pg_try_advisory_xact_lock(%s, %s)", (WAREHOUSE_LOCK_NAMESPACE, warehouse.id))
        if not self.env.cr.fetchone()[0]:
            raise UserError(_("Kho đang xử lý một đợt kiểm kê khác. Hãy thử lại sau."))

    def _snapshot(self):
        self.ensure_one()
        warehouse = self.warehouse_id
        location = warehouse.lot_stock_id
        company = warehouse.company_id
        products = self.env["product.product"].with_company(company).search([
            ("type", "=", "consu"), ("is_storable", "=", True),
            ("company_id", "in", [False, company.id]),
        ], order="id")
        if not products:
            raise UserError(_("Kho chưa có sản phẩm vật lý đang theo dõi tồn."))
        quant_model = self.env["stock.quant"].with_company(company).with_context(inventory_mode=True)
        quants = quant_model.search([
            ("product_id", "in", products.ids), ("location_id", "child_of", location.id),
            ("company_id", "=", company.id),
        ])
        by_product = {}
        for quant in quants:
            if quant.location_id != location:
                if quant.quantity or quant.reserved_quantity or quant.inventory_quantity_set:
                    raise UserError(_("Kho có hàng hoặc số đếm ở vị trí con. Hãy kiểm kê theo từng vị trí trong Odoo."))
                continue
            product_id = quant.product_id.id
            if quant.lot_id or quant.package_id or quant.owner_id or product_id in by_product:
                raise UserError(_("Vị trí tồn có sản phẩm chia theo lô, kiện, chủ sở hữu hoặc nhiều dòng. Hãy dùng Kiểm kê vật lý."))
            by_product[product_id] = quant
        return products, quant_model, by_product

    def action_download_template(self):
        self.ensure_one()
        self._require_manager()
        self._lock_batch()
        if self.state != "draft":
            raise UserError(_("Tải mẫu từ một đợt kiểm kê ở trạng thái Nháp."))
        products, _quant_model, quants = self._snapshot()
        output = io.StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(TEMPLATE_COLUMNS)
        for product in products:
            quant = quants.get(product.id)
            writer.writerow([
                product.id, csv_text(product.default_code), csv_text(product.display_name),
                quant.quantity if quant else 0, "",
            ])
        self.template_file = base64.b64encode(output.getvalue().encode("utf-8-sig"))
        query = urlencode({
            "model": self._name, "id": self.id, "field": "template_file", "download": "true",
            "filename": f"kiem-ke-{self.warehouse_id.code}-{self.id}.csv",
        })
        return {"type": "ir.actions.act_url", "url": f"/web/content?{query}", "target": "download"}

    def _read_counts(self):
        self.ensure_one()
        try:
            binary = self.with_context(bin_size=False).count_file or b""
            if len(binary) > ((MAX_CSV_BYTES + 2) // 3) * 4:
                raise UserError(_("File kiểm kê tối đa 2 MB."))
            raw = base64.b64decode(binary, validate=True)
            if not raw or len(raw) > MAX_CSV_BYTES:
                raise UserError(_("Tải file kiểm kê CSV UTF-8 tối đa 2 MB."))
            reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
            columns = reader.fieldnames or []
            if not REQUIRED_COLUMNS.issubset(columns) or len(columns) != len(set(columns)):
                raise UserError(_("CSV cần các cột product_id, sku, odoo_qty và counted_qty."))
            records = {}
            for row in reader:
                try:
                    if None in row:
                        raise ValueError
                    product_id = int(row["product_id"])
                    sku = row["sku"].strip()
                    baseline = float(row["odoo_qty"])
                    counted = float(row["counted_qty"])
                    if product_id <= 0 or not math.isfinite(baseline) or not math.isfinite(counted) or counted < 0:
                        raise ValueError
                except (AttributeError, TypeError, ValueError, OverflowError):
                    raise UserError(_("Dòng %s có mã sản phẩm hoặc số lượng không hợp lệ.", reader.line_num)) from None
                if product_id in records:
                    raise UserError(_("Dòng %s lặp lại mã sản phẩm.", reader.line_num))
                records[product_id] = (sku, baseline, counted)
        except (binascii.Error, UnicodeDecodeError, csv.Error):
            raise UserError(_("Không đọc được file CSV UTF-8. Hãy dùng mẫu tải từ Odoo.")) from None
        if not records:
            raise UserError(_("File kiểm kê chưa có dòng sản phẩm."))
        return records

    def _prepare_counts(self):
        counted = self._read_counts()
        products, quant_model, quants = self._snapshot()
        if counted.keys() != set(products.ids):
            raise UserError(_("File phải có đủ %s sản phẩm đang theo dõi tồn tại kho. Hãy tải lại mẫu.", len(products)))
        changes = []
        for product in products:
            sku, baseline, qty = counted[product.id]
            sku_in_odoo = product.default_code or ""
            if sku not in (sku_in_odoo, csv_text(sku_in_odoo)):
                raise UserError(_("SKU không khớp với mã sản phẩm %s.", product.id))
            rounding = product.uom_id.rounding
            quant = quants.get(product.id, quant_model)
            actual = quant.quantity if quant else 0
            try:
                if float_compare(actual, baseline, precision_rounding=rounding):
                    raise UserError(_("Tồn đã thay đổi sau khi lấy mẫu ở sản phẩm %s. Hãy tải mẫu mới và kiểm tra số đếm.", product.id))
                rounded_qty = float_round(qty, precision_rounding=rounding)
                if not math.isfinite(rounded_qty) or not math.isclose(qty, rounded_qty, rel_tol=0, abs_tol=1e-9):
                    raise UserError(_("Số đếm của sản phẩm %s chưa đúng bước làm tròn đơn vị tính.", product.id))
                changed = float_compare(actual, rounded_qty, precision_rounding=rounding)
            except OverflowError:
                raise UserError(_("Số lượng sản phẩm %s vượt giới hạn xử lý.", product.id)) from None
            if changed:
                if product.tracking != "none" or quant.inventory_quantity_set:
                    raise UserError(_("Sản phẩm %s đã có số đếm chờ hoặc cần kiểm kê theo lô.", product.id))
                changes.append((product.id, quant, rounded_qty))
        return quant_model, changes

    def action_queue(self):
        self.ensure_one()
        self._require_manager()
        self._lock_batch()
        if self.state != "draft":
            raise UserError(_("Chỉ đợt Nháp mới được đưa vào lịch."))
        self._lock_warehouse(self.warehouse_id)
        if self.search_count([("warehouse_id", "=", self.warehouse_id.id), ("state", "=", "ready")]):
            raise UserError(_("Kho đã có một đợt chờ lịch. Hãy xử lý hoặc rút đợt đó trước."))
        self._prepare_counts()
        super(StockCount, self).write({"state": "ready"})

    def action_reset_draft(self):
        self.ensure_one()
        self._require_manager()
        self._lock_batch()
        if self.state != "ready":
            raise UserError(_("Chỉ đợt đang chờ mới có thể rút khỏi lịch."))
        super(StockCount, self).write({"state": "draft"})

    @api.model
    def apply_queued_file(self, warehouse_code="WH"):
        self._require_manager()
        warehouse = self.env["stock.warehouse"].search([
            ("code", "=", warehouse_code), ("company_id", "=", self.env.company.id),
        ], limit=2)
        if len(warehouse) != 1:
            raise UserError(_("Không tìm thấy đúng một kho để áp dụng lịch kiểm kê."))
        self._lock_warehouse(warehouse)
        batch = self.search([("warehouse_id", "=", warehouse.id), ("state", "=", "ready")], limit=1)
        if not batch:
            return {"state": "empty", "updated": 0}
        batch._lock_batch()
        if batch.state != "ready":
            return {"state": "empty", "updated": 0}
        try:
            with self.env.cr.savepoint(flush=False):
                self.env.cr.execute("LOCK TABLE stock_quant IN SHARE ROW EXCLUSIVE MODE NOWAIT")
        except LockNotAvailable:
            raise UserError(_("Kho đang có giao dịch. File vẫn chờ cho lượt tiếp theo.")) from None
        quant_model, changes = batch._prepare_counts()
        to_apply = quant_model.browse()
        for product_id, quant, qty in changes:
            if quant:
                quant.inventory_quantity = qty
            else:
                quant = quant_model.create({
                    "product_id": product_id, "location_id": batch.location_id.id,
                    "inventory_quantity": qty,
                })
            to_apply |= quant
        if to_apply and to_apply.with_context(inventory_name=batch.name).action_apply_inventory():
            raise UserError(_("Odoo yêu cầu xử lý xung đột kiểm kê. Đợt chưa được áp dụng."))
        super(StockCount, batch).write({
            "state": "applied", "applied_at": fields.Datetime.now(), "updated_count": len(changes),
        })
        return {"state": "applied", "updated": len(changes), "batch_id": batch.id}
