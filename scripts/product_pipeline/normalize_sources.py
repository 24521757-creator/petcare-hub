import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "addons" / "seed_data"
FILES = ("products.json", "toys.json", "cat_catalog_extra.json")

with (SEED / "ban_dich_ten.csv").open(
    encoding="utf-8-sig", newline=""
) as file:
    translated_names = {
        row["sku"]: row["name_vi"]
        for row in csv.DictReader(file)
    }


def normalize(row, filename):
    url = row.get("source_url", "")
    image_name = row.get("local_image") or ""
    image_path = SEED / "images" / image_name if image_name else None

    if "petsmart.com" in url:
        source_site = "PetSmart"
    elif "chewy.com" in url:
        source_site = "Chewy"
    else:
        source_site = ""

    return {
        "source_file": filename,
        "source_site": source_site,
        "source_url": url,
        "sku": row.get("sku", ""),
        "name_en": row.get("name", ""),
        "name_vi": row.get("name_vi") or translated_names.get(row.get("sku"), ""),
        "species": row.get("species", ""),
        "brand": row.get("brand", ""),
        "category_source": row.get("category_source") or row.get("category", ""),
        "stage": row.get("stage", ""),
        "weight": row.get("weight", ""),
        "source_price": row.get("source_price"),
        "source_currency": row.get("source_currency", ""),
        "rate": row.get("rate"),
        "price_vnd_estimate": row.get("price_vnd_estimate"),
        "image_url": row.get("image_url", ""),
        "local_image": image_name,
        "image_available": bool(image_path and image_path.is_file()),
    }


normalized = []

for filename in FILES:
    rows = json.loads((SEED / filename).read_text(encoding="utf-8"))
    converted = [normalize(row, filename) for row in rows]
    normalized.extend(converted)
    print(f"{filename}: chuẩn hóa {len(converted)} bản ghi")

print("Tổng:", len(normalized))
print("Thiếu tên tiếng Việt:", sum(not row["name_vi"] for row in normalized))
print("Có tệp ảnh trên máy:", sum(row["image_available"] for row in normalized))
print("Không xác định được nguồn:", sum(not row["source_site"] for row in normalized))