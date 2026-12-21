"""One-time verified import of SKU 5287515 into the mapping test copy only."""

import base64
import csv
import hashlib
import io
import json
from pathlib import Path

from PIL import Image

EXPECTED_DB = "petcare_hub_mapping_test"
CSV_PATH = Path("/tmp/odoo_5287515_import_TEST_COPY_ONLY.csv")
SKU = "CRAWL-PETSMART-5287515"
EXTERNAL_ID = "petcare_crawl.petsmart_5287515"
EXPECTED_NAME = (
    "Simply Nourish – Thức ăn khô cho chó trưởng thành giống lớn nguyên bản "
    "- Công thức gà & gạo lứt (30 Lb)"
)
EXPECTED_IMAGE_SHA256 = "76e4a7a689e6a8d66c5ac23dde55f5352839881e3fe14e3c319c1e3e03f3cda3"

if env.cr.dbname != EXPECTED_DB:
    raise RuntimeError(f"Refusing test import on {env.cr.dbname!r}")

csv.field_size_limit(5_000_000)
with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    headers = reader.fieldnames or []
    rows = list(reader)

if len(rows) != 3:
    raise RuntimeError("Expected exactly three CSV attribute rows")
first = rows[0]
if (first.get("id") != EXTERNAL_ID or first.get("default_code") != SKU
        or first.get("name") != EXPECTED_NAME
        or first.get("list_price") != "1324750"
        or first.get("public_categ_ids/.id") != "5"
        or first.get("petcare_source_price") != "52.99"
        or first.get("petcare_source_currency") != "USD"
        or first.get("petcare_exchange_rate") != "25000"
        or first.get("petcare_source_weight") != "30 Lb"):
    raise RuntimeError("Reviewed CSV product fields changed unexpectedly")
if any(row.get("id") or row.get("default_code") or row.get("name") for row in rows[1:]):
    raise RuntimeError("Attribute continuation rows contain product identity")
if [row.get("attribute_line_ids/value_ids/.id") for row in rows] != ["1", "6", "38"]:
    raise RuntimeError("Unexpected attribute value IDs")
source_image = base64.b64decode(first.get("image_1920") or "", validate=True)
if hashlib.sha256(source_image).hexdigest() != EXPECTED_IMAGE_SHA256:
    raise RuntimeError("Image bytes differ from the reviewed JPEG")

Product = env["product.template"]
source_url = first["petcare_source_url"]
if Product.search_count([("default_code", "=", SKU)]):
    raise RuntimeError("SKU already exists in test copy")
if Product.search_count([("petcare_source_url", "=", source_url)]):
    raise RuntimeError("Source URL already exists in test copy")
if env.ref(EXTERNAL_ID, raise_if_not_found=False):
    raise RuntimeError("External ID already exists in test copy")

before = Product.search_count([])
try:
    wizard = env["base_import.import"].create({
        "res_model": "product.template",
        "file_name": CSV_PATH.name,
        "file_type": "text/csv",
        "file": CSV_PATH.read_bytes(),
    })
    options = {
        "has_headers": True,
        "separator": ",",
        "quoting": '"',
        "encoding": "utf-8-sig",
        "float_thousand_separator": ",",
        "float_decimal_separator": ".",
    }
    result = wizard.execute_import(headers, headers, options, dryrun=False)
    if result.get("messages") or len(result.get("ids", [])) != 1:
        raise RuntimeError(f"Import did not produce one clean product: {result}")

    product = Product.search([("default_code", "=", SKU)])
    if (len(product) != 1 or product.id != result["ids"][0]
            or Product.search_count([]) != before + 1):
        raise RuntimeError("Product count or SKU after import is incorrect")
    if (product.name != EXPECTED_NAME or product.list_price != 1324750
            or product.public_categ_ids.ids != [5]
            or product.petcare_source_url != source_url
            or abs(product.petcare_source_price - 52.99) > 0.0001
            or product.petcare_source_currency != "USD"
            or product.petcare_exchange_rate != 25000
            or product.petcare_source_weight != "30 Lb"):
        raise RuntimeError("Imported name, price, category or source fields are incorrect")

    lines = {
        str(line.attribute_id.name): [str(value.name) for value in line.value_ids]
        for line in product.attribute_line_ids
    }
    expected_lines = {
        "Loài thú cưng": ["Chó"],
        "Thương hiệu": ["Simply Nourish"],
        "Quy cách": ["30 Lb"],
    }
    if len(product.attribute_line_ids) != 3 or lines != expected_lines:
        raise RuntimeError(f"Imported attributes are incorrect: {lines!r}")

    image_data = base64.b64decode(product.image_1920 or b"", validate=True)
    with Image.open(io.BytesIO(image_data)) as image:
        image_size = image.size
    if min(image_size) < 500:
        raise RuntimeError(f"Imported image is too small: {image_size}")
    if env.ref(EXTERNAL_ID, raise_if_not_found=False) != product:
        raise RuntimeError("External ID does not resolve to the new product")

    env.cr.commit()
    print(json.dumps({
        "database": EXPECTED_DB,
        "count_before": before,
        "count_after": before + 1,
        "product_id": product.id,
        "sku": SKU,
        "price_vnd": product.list_price,
        "source_weight": product.petcare_source_weight,
        "image_size": image_size,
        "attributes": lines,
    }, ensure_ascii=False))
except Exception:
    env.cr.rollback()
    raise
