#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
sync_products_stock.py - API-02: đồng bộ GIÁ và TỒN KHO sản phẩm lên Odoo 19 qua POST /jsonrpc.

Đọc products_input.json (danh sách: sku, price, counted_qty) rồi, với từng SKU:
  1. tìm product.product theo default_code (SKU);
  2. cập nhật list_price trên product.template;
  3. tìm stock.quant theo sản phẩm + vị trí kho, ghi inventory_quantity (context inventory_mode)
     rồi gọi action_apply_inventory;
  4. đọc lại giá và tồn kho để xác nhận.

Nguyên tắc an toàn:
  - Kiểm tra TOÀN BỘ SKU trước. Chỉ cần một SKU sai/trùng thì báo rõ và KHÔNG cập nhật sản phẩm nào.
  - Tồn kho đặt theo SỐ TUYỆT ĐỐI (counted_qty), không cộng dồn: gửi lại cùng số lượng thì tồn không đổi.
  - Sản phẩm không có trong file không bị đụng tới; script đối chiếu trước/sau để chứng minh.

Tài khoản đăng nhập lấy từ biến môi trường (không ghi mật khẩu vào code):
  ODOO_URL (mặc định https://petcare-hub-shared-demo.onrender.com/), ODOO_DB (mặc định petcare_hub),
  ODOO_LOGIN, ODOO_PASSWORD (nếu thiếu và đang chạy tay, script sẽ hỏi).

Mã thoát: 0 thành công | 1 lỗi cấu hình/đăng nhập/file đầu vào | 2 SKU không hợp lệ (chưa sửa gì)
          3 lỗi khi cập nhật hoặc kết quả đọc lại không khớp.
"""
import argparse
import getpass
import itertools
import json
import logging
import os
import sys
import urllib.error
import urllib.request

EXIT_OK, EXIT_CONFIG, EXIT_SKU, EXIT_APPLY = 0, 1, 2, 3
EPS = 1e-6
log = logging.getLogger("sync_products_stock")


class OdooError(Exception):
    """Lỗi trả về từ Odoo hoặc lỗi kết nối."""


class SkuError(Exception):
    """SKU không hợp lệ: đã kiểm tra xong và chưa cập nhật gì."""


class Odoo:
    def __init__(self, url, db, login, password, timeout=60):
        self.url = url.rstrip("/")
        self.db, self.login, self.password, self.timeout = db, login, password, timeout
        self.uid = None
        self._ids = itertools.count(1)

    def _call(self, service, method, args):
        payload = {"jsonrpc": "2.0", "method": "call",
                   "params": {"service": service, "method": method, "args": args},
                   "id": next(self._ids)}
        req = urllib.request.Request(self.url + "/jsonrpc",
                                     data=json.dumps(payload).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, OSError) as exc:
            raise OdooError("Không kết nối được tới %s: %s" % (self.url, exc))
        if body.get("error"):
            err = body["error"]
            data = err.get("data") or {}
            raise OdooError(data.get("message") or err.get("message") or "Lỗi không rõ từ Odoo")
        return body.get("result")

    def authenticate(self):
        uid = self._call("common", "login", [self.db, self.login, self.password])
        if not uid:
            raise OdooError("Đăng nhập thất bại: sai tài khoản, mật khẩu hoặc tên DB (%s)" % self.db)
        self.uid = uid
        return uid

    def execute(self, model, method, args=None, kwargs=None):
        return self._call("object", "execute_kw",
                          [self.db, self.uid, self.password, model, method, args or [], kwargs or {}])


# ----------------------------------------------------------------------------- đầu vào
def load_input(path):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError:
        raise ValueError("Không thấy file đầu vào: %s" % path)
    except json.JSONDecodeError as exc:
        raise ValueError("File %s không phải JSON hợp lệ: %s" % (path, exc))
    if not isinstance(data, list) or not data:
        raise ValueError("File %s phải là danh sách (mảng) không rỗng" % path)
    problems, items, seen = [], [], set()
    for i, row in enumerate(data, start=1):
        if not isinstance(row, dict):
            problems.append("Dòng %d: phải là đối tượng {sku, price, counted_qty}" % i)
            continue
        sku = row.get("sku")
        if not isinstance(sku, str) or not sku.strip():
            problems.append("Dòng %d: thiếu sku" % i)
            continue
        sku = sku.strip()
        if sku in seen:
            problems.append("Dòng %d: SKU %s bị lặp trong file" % (i, sku))
        seen.add(sku)
        price, qty = row.get("price"), row.get("counted_qty")
        for name, val in (("price", price), ("counted_qty", qty)):
            if val is not None and (isinstance(val, bool) or not isinstance(val, (int, float)) or val < 0):
                problems.append("Dòng %d (%s): %s phải là số >= 0" % (i, sku, name))
        if price is None and qty is None:
            problems.append("Dòng %d (%s): cần ít nhất một trong price hoặc counted_qty" % (i, sku))
        items.append({"sku": sku, "price": price, "counted_qty": qty})
    if problems:
        raise ValueError("File đầu vào có lỗi:\n  - " + "\n  - ".join(problems))
    return items


# ----------------------------------------------------------------------------- tra cứu Odoo
def resolve_location(odoo, location_name, warehouse_code):
    if location_name:
        locs = odoo.execute("stock.location", "search_read",
                            [[("complete_name", "=", location_name), ("usage", "=", "internal")]],
                            {"fields": ["id", "complete_name"]})
        if len(locs) != 1:
            raise ValueError("Không tìm đúng 1 vị trí kho tên '%s' (tìm thấy %d). "
                             "Xem Inventory > Configuration > Locations." % (location_name, len(locs)))
        return locs[0]["id"], locs[0]["complete_name"]
    domain = [("code", "=", warehouse_code)] if warehouse_code else []
    whs = odoo.execute("stock.warehouse", "search_read", [domain],
                       {"fields": ["id", "name", "code", "lot_stock_id"], "order": "id"})
    if not whs:
        raise ValueError("Không tìm thấy kho nào (mã kho: %s)" % (warehouse_code or "bất kỳ"))
    if len(whs) > 1:
        names = ", ".join("%s (%s)" % (w["name"], w["code"]) for w in whs)
        raise ValueError("Có nhiều kho: %s. Hãy chỉ định --warehouse-code hoặc --location." % names)
    loc = whs[0]["lot_stock_id"]  # dạng [id, "WH/Stock"]
    return loc[0], loc[1]


def find_products(odoo, skus):
    rows = odoo.execute("product.product", "search_read", [[("default_code", "in", skus)]],
                        {"fields": ["id", "default_code", "name", "product_tmpl_id", "is_storable"]})
    by_sku = {}
    for r in rows:
        by_sku.setdefault(r["default_code"], []).append(r)
    missing = [s for s in skus if s not in by_sku]
    duplicated = [s for s, lst in by_sku.items() if len(lst) > 1]
    return by_sku, missing, duplicated


def read_prices(odoo, tmpl_ids):
    if not tmpl_ids:
        return {}
    rows = odoo.execute("product.template", "read", [list(tmpl_ids), ["list_price"]])
    return {r["id"]: r["list_price"] for r in rows}


def read_quants(odoo, product_ids, loc_id):
    """Trả về {product_id: [quant,...]} tại đúng vị trí loc_id."""
    out = {}
    if not product_ids:
        return out
    rows = odoo.execute("stock.quant", "search_read",
                        [[("product_id", "in", list(product_ids)), ("location_id", "=", loc_id)]],
                        {"fields": ["id", "product_id", "quantity", "inventory_quantity"]})
    for r in rows:
        out.setdefault(r["product_id"][0], []).append(r)
    return out


def snapshot_all(odoo, loc_id):
    """Giá + tồn của MỌI sản phẩm (key = id biến thể) để chứng minh sản phẩm khác không đổi."""
    prods = odoo.execute("product.product", "search_read", [[]],
                         {"fields": ["id", "default_code", "product_tmpl_id"]})
    prices = {r["id"]: r["list_price"] for r in
              odoo.execute("product.template", "search_read", [[]], {"fields": ["id", "list_price"]})}
    qty = {}
    for q in odoo.execute("stock.quant", "search_read", [[("location_id", "=", loc_id)]],
                          {"fields": ["product_id", "quantity"]}):
        qty[q["product_id"][0]] = qty.get(q["product_id"][0], 0.0) + q["quantity"]
    return {p["id"]: {"sku": p["default_code"] or "(không có SKU)",
                      "price": prices.get(p["product_tmpl_id"][0]),
                      "qty": qty.get(p["id"], 0.0)} for p in prods}


# ----------------------------------------------------------------------------- kiểm tra + cập nhật
def validate(odoo, items, loc_id, enable_tracking):
    """Kiểm tra toàn bộ SKU. Có lỗi thì raise SkuError, chưa ghi gì vào Odoo."""
    skus = [it["sku"] for it in items]
    by_sku, missing, duplicated = find_products(odoo, skus)
    errors = []
    if missing:
        errors.append("SKU không tồn tại (hoặc đã lưu trữ): " + ", ".join(missing))
    if duplicated:
        errors.append("SKU trùng ở nhiều sản phẩm: " + ", ".join(duplicated))
    if errors:
        raise SkuError("\n  - ".join(errors))
    plan = []
    for it in items:
        prod = by_sku[it["sku"]][0]
        plan.append(dict(it, product=prod))
    price_templates = {p["product"]["product_tmpl_id"][0] for p in plan if p["price"] is not None}
    if price_templates:
        variants = odoo.execute(
            "product.product", "search_read",
            [[("product_tmpl_id", "in", list(price_templates))]],
            {"fields": ["id", "product_tmpl_id"]},
        )
        variant_counts = {}
        for variant in variants:
            tmpl_id = variant["product_tmpl_id"][0]
            variant_counts[tmpl_id] = variant_counts.get(tmpl_id, 0) + 1
        affected = [p["sku"] for p in plan if p["price"] is not None
                    and variant_counts.get(p["product"]["product_tmpl_id"][0], 0) != 1]
        if affected:
            raise SkuError("Không đổi giá theo SKU cho sản phẩm có nhiều biến thể hoặc không đọc được biến thể: "
                           + ", ".join(affected))
    wants_stock = [p for p in plan if p["counted_qty"] is not None]
    untracked = [p["sku"] for p in wants_stock if not p["product"].get("is_storable")]
    if untracked and not enable_tracking:
        raise SkuError("Sản phẩm chưa bật theo dõi tồn kho (Track Inventory): %s. "
                       "Bật trên Odoo hoặc chạy với --enable-tracking." % ", ".join(untracked))
    quants = read_quants(odoo, [p["product"]["id"] for p in wants_stock], loc_id)
    multi = [p["sku"] for p in wants_stock if len(quants.get(p["product"]["id"], [])) > 1]
    if multi:
        raise SkuError("Sản phẩm có nhiều dòng tồn tại vị trí này (lô/serial), script chưa hỗ trợ: " + ", ".join(multi))
    tmpl_prices = read_prices(odoo, {p["product"]["product_tmpl_id"][0] for p in plan})
    for p in plan:
        p["tmpl_id"] = p["product"]["product_tmpl_id"][0]
        p["old_price"] = tmpl_prices.get(p["tmpl_id"])
        qs = quants.get(p["product"]["id"], [])
        p["quant"] = qs[0] if qs else None
        p["old_qty"] = qs[0]["quantity"] if qs else 0.0
    return plan


def describe(p):
    parts = []
    if p["price"] is not None:
        parts.append("giá %s -> %s" % (format(p["old_price"], ",.0f"), format(p["price"], ",.0f")))
    if p["counted_qty"] is not None:
        parts.append("tồn %s -> %s" % (format(p["old_qty"], "g"), format(p["counted_qty"], "g")))
    return "%s: %s" % (p["sku"], "; ".join(parts))


def apply_one(odoo, p, loc_id, enable_tracking):
    ctx = {"context": {"inventory_mode": True}}
    if p["price"] is not None:
        if p["old_price"] is not None and abs(p["old_price"] - p["price"]) < EPS:
            log.info("%s: giá đã đúng (%s), giữ nguyên", p["sku"], format(p["price"], ",.0f"))
        else:
            odoo.execute("product.template", "write", [[p["tmpl_id"]], {"list_price": p["price"]}])
            log.info("%s: đã đổi giá %s -> %s", p["sku"], format(p["old_price"], ",.0f"), format(p["price"], ",.0f"))
    if p["counted_qty"] is None:
        return
    if enable_tracking and not p["product"].get("is_storable"):
        odoo.execute("product.template", "write", [[p["tmpl_id"]], {"is_storable": True}])
        log.info("%s: đã bật Track Inventory", p["sku"])
    if abs(p["old_qty"] - p["counted_qty"]) < EPS and p["quant"] is not None:
        log.info("%s: tồn đã đúng (%s), không điều chỉnh (gửi lại cùng số lượng không làm đổi tồn)",
                 p["sku"], format(p["counted_qty"], "g"))
        return
    if p["quant"] is None:
        if abs(p["counted_qty"]) < EPS:
            log.info("%s: chưa có dòng tồn và số đếm = 0, không cần tạo", p["sku"])
            return
        quant_id = odoo.execute("stock.quant", "create",
                                [{"product_id": p["product"]["id"], "location_id": loc_id,
                                  "inventory_quantity": p["counted_qty"]}], ctx)
        if isinstance(quant_id, list):
            quant_id = quant_id[0]
        log.info("%s: chưa có dòng tồn, đã tạo dòng mới (id %s)", p["sku"], quant_id)
    else:
        quant_id = p["quant"]["id"]
        odoo.execute("stock.quant", "write", [[quant_id], {"inventory_quantity": p["counted_qty"]}], ctx)
    odoo.execute("stock.quant", "action_apply_inventory", [[quant_id]], ctx)
    log.info("%s: đã áp dụng tồn kho %s -> %s", p["sku"], format(p["old_qty"], "g"), format(p["counted_qty"], "g"))


def verify(odoo, plan, loc_id):
    tmpl_prices = read_prices(odoo, {p["tmpl_id"] for p in plan})
    quants = read_quants(odoo, [p["product"]["id"] for p in plan if p["counted_qty"] is not None], loc_id)
    bad = []
    for p in plan:
        parts = []
        if p["price"] is not None:
            now = tmpl_prices.get(p["tmpl_id"])
            ok = now is not None and abs(now - p["price"]) < EPS
            parts.append("giá %s %s" % (format(now, ",.0f"), "OK" if ok else "SAI (mong đợi %s)" % format(p["price"], ",.0f")))
            if not ok:
                bad.append("%s: giá sau cập nhật là %s" % (p["sku"], now))
        if p["counted_qty"] is not None:
            qs = quants.get(p["product"]["id"], [])
            now = qs[0]["quantity"] if qs else 0.0
            ok = abs(now - p["counted_qty"]) < EPS
            parts.append("tồn %s %s" % (format(now, "g"), "OK" if ok else "SAI (mong đợi %s)" % format(p["counted_qty"], "g")))
            if not ok:
                bad.append("%s: tồn sau cập nhật là %s" % (p["sku"], now))
        log.info("Đọc lại %s: %s", p["sku"], "; ".join(parts))
    return bad


def check_others(before, after, target_ids):
    changed = []
    for pid, old in before.items():
        if pid in target_ids:
            continue
        new = after.get(pid)
        if new is None or abs((old["price"] or 0) - (new["price"] or 0)) > EPS or abs(old["qty"] - new["qty"]) > EPS:
            changed.append("%s: trước %s / %s, sau %s / %s" % (
                old["sku"], old["price"], old["qty"], new and new["price"], new and new["qty"]))
    return changed


# ----------------------------------------------------------------------------- chạy
def run(args):
    login = os.environ.get("ODOO_LOGIN")
    password = os.environ.get("ODOO_PASSWORD")
    if not login:
        log.error("Thiếu biến môi trường ODOO_LOGIN")
        return EXIT_CONFIG
    if not password:
        if sys.stdin.isatty():
            password = getpass.getpass("Mật khẩu Odoo của %s: " % login)
        else:
            log.error("Thiếu biến môi trường ODOO_PASSWORD")
            return EXIT_CONFIG
    odoo = Odoo(os.environ.get("ODOO_URL", "https://petcare-hub-shared-demo.onrender.com/"), os.environ.get("ODOO_DB", "petcare_hub"), login, password)
    try:
        items = load_input(args.input)
    except ValueError as exc:
        log.error("%s", exc)
        return EXIT_CONFIG
    log.info("Bắt đầu đồng bộ: %d SKU từ %s -> %s (DB %s)", len(items), args.input, odoo.url, odoo.db)
    try:
        odoo.authenticate()
        log.info("Đăng nhập thành công (uid=%s)", odoo.uid)
        loc_id, loc_name = resolve_location(odoo, args.location, args.warehouse_code)
        log.info("Vị trí kho dùng để điều chỉnh tồn: %s (id=%s)", loc_name, loc_id)
    except (OdooError, ValueError) as exc:
        log.error("%s", exc)
        return EXIT_CONFIG
    try:
        plan = validate(odoo, items, loc_id, args.enable_tracking)
    except SkuError as exc:
        log.error("Dừng, KHÔNG cập nhật sản phẩm nào. Lý do:\n  - %s", exc)
        return EXIT_SKU
    except OdooError as exc:
        log.error("Lỗi khi kiểm tra SKU: %s", exc)
        return EXIT_APPLY
    log.info("Kiểm tra SKU đạt (%d/%d). Kế hoạch:", len(plan), len(items))
    for p in plan:
        log.info("  %s", describe(p))
    if args.dry_run:
        log.info("--dry-run: không ghi gì vào Odoo.")
        return EXIT_OK
    try:
        before = snapshot_all(odoo, loc_id) if args.check_others else None
        for p in plan:
            apply_one(odoo, p, loc_id, args.enable_tracking)
        bad = verify(odoo, plan, loc_id)
        if before is not None:
            changed = check_others(before, snapshot_all(odoo, loc_id), {p["product"]["id"] for p in plan})
            if changed:
                bad.append("Sản phẩm không có trong file nhưng bị thay đổi:\n    " + "\n    ".join(changed))
            else:
                log.info("Đối chiếu %d sản phẩm khác không có trong file: không có thay đổi.", len(before) - len(plan))
    except OdooError as exc:
        log.error("Lỗi khi cập nhật (một số sản phẩm có thể đã được cập nhật, xem log): %s", exc)
        return EXIT_APPLY
    if bad:
        log.error("Kết quả đọc lại không khớp:\n  - %s", "\n  - ".join(bad))
        return EXIT_APPLY
    log.info("Hoàn tất: %d SKU đã đồng bộ đúng.", len(plan))
    return EXIT_OK


def main(argv=None):
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description="Đồng bộ giá và tồn kho sản phẩm lên Odoo 19 (JSON-RPC).")
    ap.add_argument("--input", default=os.path.join(here, "products_input.json"), help="File JSON đầu vào")
    ap.add_argument("--location", help="Tên đầy đủ vị trí kho, ví dụ WH/Stock (mặc định: vị trí tồn của kho duy nhất)")
    ap.add_argument("--warehouse-code", help="Mã kho (khi hệ thống có nhiều kho)")
    ap.add_argument("--dry-run", action="store_true", help="Chỉ kiểm tra và in kế hoạch, không ghi vào Odoo")
    ap.add_argument("--enable-tracking", action="store_true", help="Tự bật Track Inventory cho sản phẩm chưa bật (mặc định: báo lỗi)")
    ap.add_argument("--no-check-others", dest="check_others", action="store_false",
                    help="Bỏ bước đối chiếu sản phẩm khác không thay đổi")
    ap.add_argument("--log-file", default=os.path.join(here, "sync_products_stock.log"), help="File log")
    args = ap.parse_args(argv)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s", "%Y-%m-%d %H:%M:%S")
    log.setLevel(logging.INFO)
    for handler in (logging.StreamHandler(sys.stdout), logging.FileHandler(args.log_file, encoding="utf-8")):
        handler.setFormatter(fmt)
        log.addHandler(handler)
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
