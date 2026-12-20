import csv
import json
from decimal import Decimal, ROUND_HALF_UP

from convert_preview import ROOT, fields, normalized, product_rows

DATA_DIR = ROOT / "docs" / "data_mapping"
OUTPUT = DATA_DIR / "crawled_preview_DO_NOT_IMPORT.csv"
ID_MAP = DATA_DIR / "odoo_existing_ids_LOCAL.csv"

SAMPLES = (
    ("petsmart_5252900_live.json", "LAB3-PETSMART-5252900"),
    ("chewy_126531_from_saved_html.json", "TOY-CHEWY-126531"),
)

with ID_MAP.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    if reader.fieldnames != ["default_code", "id"]:
        raise ValueError("File ID cục bộ phải có hai cột: default_code,id")
    existing_ids = {}
    for row in reader:
        sku = row["default_code"].strip()
        external_id = row["id"].strip()
        if not sku or not external_id or sku in existing_ids:
            raise ValueError(f"Mã sản phẩm hoặc ID không hợp lệ: {row}")
        existing_ids[sku] = external_id

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()

    for filename, odoo_sku in SAMPLES:
        raw = json.loads((DATA_DIR / filename).read_text(encoding="utf-8-sig"))
        old = next(row for row in normalized if row["sku"] == odoo_sku)

        expected_id = odoo_sku.rsplit("-", 1)[-1]
        if raw["source_product_id"] != expected_id:
            raise ValueError(f"ID nguồn không khớp: {odoo_sku}")
        if raw["source_site"] != old["source_site"]:
            raise ValueError(f"Nguồn không khớp: {odoo_sku}")
        if raw["source_currency"] != "USD":
            raise ValueError(f"Tiền tệ chưa hỗ trợ: {odoo_sku}")

        source_price = Decimal(raw["source_price"])
        rate = Decimal(str(old["rate"]))
        price_vnd = (source_price * rate).quantize(
            Decimal("1"), rounding=ROUND_HALF_UP
        )

        item = old.copy()
        item.update({
            "name_en": raw["name_en"],
            "brand": raw["brand"],
            "source_price": raw["source_price"],
            "source_currency": raw["source_currency"],
            "price_vnd_estimate": str(price_vnd),
            "source_url": raw["source_url"],
            "image_url": raw["image_url"],
            "image_available": False,
        })

        if odoo_sku not in existing_ids:
            raise ValueError(f"Chưa có ID Odoo cho {odoo_sku}")
        rows = product_rows(item)
        rows[0]["id"] = existing_ids[odoo_sku]
        writer.writerows(rows)
        print(
            odoo_sku,
            "giá cũ:", old["price_vnd_estimate"],
            "giá nguồn mới:", raw["source_price"], "USD",
            "giá quy đổi xem trước:", price_vnd, "VND",
        )

print("Đã tạo:", OUTPUT)
