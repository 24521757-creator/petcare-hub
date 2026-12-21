"""Read the current stock of all active physical products in the demo warehouse."""
import argparse
import csv
import os
from datetime import datetime, timezone
from pathlib import Path
from tempfile import NamedTemporaryFile

from sync_products_stock import Odoo, OdooError


def spreadsheet_text(value):
    text = value or ""
    if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n")):
        return "'" + text
    return text


def export_stock(path, warehouse_name, products):
    path.parent.mkdir(parents=True, exist_ok=True)
    captured_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    temporary_file = NamedTemporaryFile(
        mode="w", encoding="utf-8-sig", newline="", dir=path.parent, delete=False
    )
    temporary_path = Path(temporary_file.name)
    try:
        with temporary_file:
            writer = csv.writer(temporary_file)
            writer.writerow([
                "captured_at_utc", "warehouse", "product_id", "sku", "product_name",
                "track_inventory", "on_hand", "free_qty",
            ])
            for product in products:
                tracked = product["is_storable"]
                writer.writerow([
                    captured_at, spreadsheet_text(warehouse_name), product["id"],
                    spreadsheet_text(product["default_code"]),
                    spreadsheet_text(product["display_name"]), int(tracked),
                    product["qty_available"] if tracked else "",
                    product["free_qty"] if tracked else "",
                ])
        temporary_path.replace(path)
    finally:
        temporary_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, help="File CSV tồn kho theo từng biến thể")
    args = parser.parse_args()

    try:
        odoo = Odoo(*(os.environ[key] for key in (
            "ODOO_URL", "ODOO_DB", "ODOO_LOGIN", "ODOO_PASSWORD"
        )))
        odoo.authenticate()
        warehouses = odoo.execute(
            "stock.warehouse", "search_read", [[("code", "=", os.environ.get("ODOO_WAREHOUSE", "WH"))]],
            {"fields": ["id", "lot_stock_id", "company_id"]},
        )
        if len(warehouses) != 1:
            raise ValueError("Phải tìm được đúng một kho theo mã đã cấu hình.")
        warehouse = warehouses[0]
        company_id = warehouse["company_id"][0]
        products = odoo.execute(
            "product.product", "search_read",
            [[("active", "=", True), ("type", "=", "consu"), ("company_id", "in", [False, company_id])]],
            {"fields": ["id", "default_code", "display_name", "is_storable", "qty_available", "free_qty"],
             "order": "id",
             "context": {"warehouse_id": warehouse["id"], "allowed_company_ids": [company_id]}},
        )
        if not products:
            raise ValueError("Không tìm thấy sản phẩm vật lý đang hoạt động trong danh mục.")
        warehouse_name = warehouse["lot_stock_id"][1]
        if args.csv is not None:
            export_stock(args.csv, warehouse_name, products)
    except (KeyError, OdooError, OSError, ValueError) as exc:
        raise SystemExit(f"Không đọc được tồn kho: {exc}") from None

    tracked = [product for product in products if product["is_storable"]]
    print(f"Kho: {warehouse_name}")
    print(f"Sản phẩm vật lý: {len(products)} | Theo dõi tồn: {len(tracked)} | "
          f"Chưa theo dõi tồn: {len(products) - len(tracked)}")
    print(f"Tổng hiện có: {sum(product['qty_available'] for product in tracked):g}")
    print(f"Tổng có thể sử dụng: {sum(product['free_qty'] for product in tracked):g}")
    if args.csv is not None:
        print(f"CSV: {args.csv} ({len(products)} dòng sản phẩm)")
    print("Xem số lượng của từng sản phẩm trong Odoo → Tồn kho → Báo cáo → Tồn kho.")


if __name__ == "__main__":
    main()
