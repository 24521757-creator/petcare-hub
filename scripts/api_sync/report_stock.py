"""Read the current stock of all active physical products in the demo warehouse."""
import os

from sync_products_stock import Odoo, OdooError


def main():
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
            [[("type", "=", "consu"), ("company_id", "in", [False, company_id])]],
            {"fields": ["is_storable", "qty_available", "free_qty"],
             "context": {"warehouse_id": warehouse["id"], "allowed_company_ids": [company_id]}},
        )
        if not products:
            raise ValueError("Không tìm thấy sản phẩm vật lý đang hoạt động trong danh mục.")
    except (KeyError, OdooError, ValueError) as exc:
        raise SystemExit(f"Không đọc được tồn kho: {exc}") from None

    tracked = [product for product in products if product["is_storable"]]
    print(f"Kho: {warehouse['lot_stock_id'][1]}")
    print(f"Sản phẩm vật lý: {len(products)} | Theo dõi tồn: {len(tracked)} | "
          f"Chưa theo dõi tồn: {len(products) - len(tracked)}")
    print(f"Tổng hiện có: {sum(product['qty_available'] for product in tracked):g}")
    print(f"Tổng có thể sử dụng: {sum(product['free_qty'] for product in tracked):g}")
    print("Xem số lượng của từng sản phẩm trong Odoo → Tồn kho → Báo cáo → Tồn kho.")


if __name__ == "__main__":
    main()
