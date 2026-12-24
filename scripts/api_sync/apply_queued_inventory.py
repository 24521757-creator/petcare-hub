"""Apply the ready CSV inventory count in Odoo in one server transaction."""
import argparse
import os
import re
from pathlib import Path

from sync_products_stock import Odoo, OdooError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-stale", action="store_true",
                        help="Báo khi mẫu đã cũ để lịch có thể tiếp tục đọc tồn.")
    args = parser.parse_args()

    try:
        odoo = Odoo(*(os.environ[key] for key in (
            "ODOO_URL", "ODOO_DB", "ODOO_LOGIN", "ODOO_PASSWORD"
        )), timeout=240)
        odoo.authenticate()
        result = odoo.execute(
            "petcare.stock.count", "apply_queued_file",
            [os.environ.get("ODOO_WAREHOUSE", "WH")],
        )
    except OdooError as exc:
        stale_count = re.fullmatch(
            r"Tồn đã thay đổi sau khi lấy mẫu ở sản phẩm (\d+)\. Hãy tải mẫu mới và kiểm tra số đếm\.",
            str(exc),
        )
        if not args.skip_stale or not stale_count:
            raise SystemExit(f"Không áp dụng được đợt kiểm kê: {exc}") from None

        message = (
            f"Đợt kiểm kê chưa được áp dụng vì tồn sản phẩm {stale_count[1]} đã thay đổi. "
            "Rút file cũ khỏi lịch, tải mẫu mới và kiểm tra số đếm trước khi đưa vào lịch lại."
        )
        print(f"::warning::{message}" if os.getenv("GITHUB_ACTIONS") == "true" else message)
        if summary_path := os.getenv("GITHUB_STEP_SUMMARY"):
            with Path(summary_path).open("a", encoding="utf-8") as summary:
                summary.write(f"### Đợt kiểm kê chưa được áp dụng\n\n{message}\n")
        return
    except KeyError as exc:
        raise SystemExit(f"Không áp dụng được đợt kiểm kê: {exc}") from None

    if result.get("state") == "empty":
        print("Kho chưa có file đã đưa vào lịch.")
    elif result.get("state") == "applied":
        print(f"Đã áp dụng đợt kiểm kê. Số sản phẩm được điều chỉnh: {result['updated']}.")
    else:
        raise SystemExit("Odoo trả kết quả kiểm kê không hợp lệ.")


if __name__ == "__main__":
    main()
