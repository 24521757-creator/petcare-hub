import base64
import csv
import json
import re

from normalize_sources import ROOT, SEED, normalized

TEMPLATE = ROOT / "docs" / "data_mapping" / "odoo_product_import_template.csv"
CATEGORY_MAP = ROOT / "scripts" / "product_pipeline" / "category_map.json"
OUTPUT = ROOT / "docs" / "data_mapping" / "preview_DO_NOT_IMPORT.csv"

SAMPLE_SKUS = (
    "LAB3-PETSMART-5252900",
    "TOY-CHEWY-126531",
    "CAT-CH-DRY-166268",
)

with TEMPLATE.open(encoding="utf-8-sig", newline="") as file:
    fields = next(csv.reader(file))

categories = json.loads(CATEGORY_MAP.read_text(encoding="utf-8"))


def stage_from_name(name):
    name = name.lower()
    if re.search(r"\b(puppy|kitten)\b", name):
        return "Thú cưng nhỏ"
    if re.search(r"\bsenior\b", name):
        return "Lớn tuổi"
    if re.search(r"\badult\b", name):
        return "Trưởng thành"
    if re.search(r"\ball life stages\b|\ball ages\b", name):
        return "Mọi lứa tuổi"
    return ""


def product_rows(item):
    category = categories[item["category_source"]]
    if "veterinary-diets" in item["source_url"]:
        category = "Chó / Thức ăn cho chó / Dinh dưỡng thú y"

    image = ""
    if item["image_available"]:
        path = SEED / "images" / item["local_image"]
        image = base64.b64encode(path.read_bytes()).decode("ascii")

    first = {field: "" for field in fields}
    first.update({
        "name": item["name_vi"],
        "default_code": item["sku"],
        "list_price": item["price_vnd_estimate"],
        "public_categ_ids": category,
        "image_1920": image,
        "petcare_source_price": item["source_price"],
        "petcare_source_url": item["source_url"],
        "petcare_source_currency": item["source_currency"],
        "petcare_exchange_rate": item["rate"],
        "petcare_source_weight": item["weight"],
    })

    stage = item["stage"]
    if not stage and item["source_file"] == "products.json":
        stage = stage_from_name(item["name_en"])

    attributes = [
        ("Loài thú cưng", item["species"]),
        ("Thương hiệu", item["brand"]),
        ("Quy cách", item["weight"]),
        ("Độ tuổi", stage),
    ]
    attributes = [(name, value) for name, value in attributes if value]

    result = []
    for index, (name, value) in enumerate(attributes):
        row = first.copy() if index == 0 else {field: "" for field in fields}
        row["attribute_line_ids/attribute_id"] = name
        row["attribute_line_ids/value_ids"] = f"{name}: {value}"
        result.append(row)

    return result


if __name__ == "__main__":
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()

        for sku in SAMPLE_SKUS:
            item = next(row for row in normalized if row["sku"] == sku)
            writer.writerows(product_rows(item))
            print(item["source_site"], sku, "có ảnh:", item["image_available"])

    print("Đã tạo:", OUTPUT)