"""API-03: update a single outgoing delivery by its exact reference."""
import argparse
import getpass
import json
import os
from pathlib import Path

from sync_products_stock import Odoo, OdooError

FIELDS = ["id", "name", "origin", "carrier_tracking_ref"]


def sync(client, name, tracking, dry_run=False):
    rows = client.execute("stock.picking", "search_read",
                          [[["name", "=", name], ["picking_type_code", "=", "outgoing"]]],
                          {"fields": FIELDS, "limit": 2})
    if len(rows) != 1 or rows[0]["name"] != name:
        raise ValueError(f"Tìm được {len(rows)} phiếu giao cho {name!r}. Dừng trước bước ghi.")
    before = rows[0]
    print("Trước:", before)
    if dry_run:
        return
    if before["carrier_tracking_ref"] != tracking:
        if client.execute("stock.picking", "write", [[before["id"]], {"carrier_tracking_ref": tracking}]) is not True:
            raise OdooError("Odoo chưa xác nhận cập nhật.")
    after = client.execute("stock.picking", "read", [[before["id"]]], {"fields": FIELDS})
    if len(after) != 1 or (after[0]["id"], after[0]["name"], after[0]["carrier_tracking_ref"]) != (before["id"], name, tracking):
        raise OdooError("Kết quả đọc lại không khớp phiếu hoặc mã vận đơn.")
    print("Sau:", after[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path(__file__).with_name("tracking_input.json"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not all(isinstance(data.get(k), str) and data[k].strip()
                                              for k in ("picking_name", "tracking_number")):
        raise ValueError("Cần picking_name và tracking_number trong file JSON.")
    client = Odoo(os.getenv("ODOO_URL", "http://localhost:8070"), os.getenv("ODOO_DB", "petcare_hub"),
                  os.getenv("ODOO_LOGIN") or input("Tài khoản Odoo: "),
                  os.getenv("ODOO_PASSWORD") or getpass.getpass("Mật khẩu Odoo: "))
    client.authenticate()
    sync(client, data["picking_name"].strip(), data["tracking_number"].strip(), args.dry_run)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, OdooError) as exc:
        raise SystemExit(str(exc))
