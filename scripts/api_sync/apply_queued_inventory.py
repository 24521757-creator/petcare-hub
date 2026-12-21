"""Apply the ready CSV inventory count in Odoo in one server transaction."""
import os

from sync_products_stock import Odoo, OdooError


def main():
    try:
        odoo = Odoo(*(os.environ[key] for key in (
            "ODOO_URL", "ODOO_DB", "ODOO_LOGIN", "ODOO_PASSWORD"
        )), timeout=240)
        odoo.authenticate()
        result = odoo.execute(
            "petcare.stock.count", "apply_queued_file",
            [os.environ.get("ODOO_WAREHOUSE", "WH")],
        )
    except (KeyError, OdooError) as exc:
        raise SystemExit(f"Không áp dụng được đợt kiểm kê: {exc}") from None

    if result.get("state") == "empty":
        print("Kho chưa có file đã đưa vào lịch.")
    elif result.get("state") == "applied":
        print(f"Đã áp dụng đợt kiểm kê. Số sản phẩm được điều chỉnh: {result['updated']}.")
    else:
        raise SystemExit("Odoo trả kết quả kiểm kê không hợp lệ.")


if __name__ == "__main__":
    main()
