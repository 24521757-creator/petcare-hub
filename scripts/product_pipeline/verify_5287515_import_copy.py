"""Dry-run SKU 5287515 on the isolated Odoo mapping copy only.

Copy this script and the generated local CSV into the Odoo container, then
run it with ``exec(open('/tmp/verify_5287515_import_copy.py').read())`` piped
to ``odoo shell``. The CSV path is
``/tmp/odoo_5287515_import_TEST_COPY_ONLY.csv``.
"""

import base64
import csv
import json
from pathlib import Path

EXPECTED_DB = "petcare_hub_mapping_test"
CSV_PATH = Path("/tmp/odoo_5287515_import_TEST_COPY_ONLY.csv")
SKU = "CRAWL-PETSMART-5287515"

if env.cr.dbname != EXPECTED_DB:
    raise RuntimeError(f"Refusing import test on {env.cr.dbname!r}")

csv.field_size_limit(5_000_000)
with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    headers = reader.fieldnames or []
    rows = list(reader)

if len(rows) != 3 or rows[0].get("default_code") != SKU:
    raise RuntimeError("Unexpected CSV contents")
first = rows[0]
if (first.get("name") !=
        "Simply Nourish – Thức ăn khô cho chó trưởng thành giống lớn nguyên bản - Công thức gà & gạo lứt (30 Lb)"
        or first.get("list_price") != "1324750"
        or first.get("petcare_source_weight") != "30 Lb"
        or first.get("public_categ_ids/.id") != "5"):
    raise RuntimeError("Reviewed product fields changed unexpectedly")
if [row.get("attribute_line_ids/value_ids/.id") for row in rows] != ["1", "6", "38"]:
    raise RuntimeError("Unexpected attribute value IDs")
image = base64.b64decode(first.get("image_1920") or "", validate=True)
if not image.startswith(b"\xff\xd8\xff"):
    raise RuntimeError("Missing or invalid JPEG image")

Product = env["product.template"]
source_url = first["petcare_source_url"]
if Product.search_count([("default_code", "=", SKU)]):
    raise RuntimeError("SKU already exists in test copy")
if Product.search_count([("petcare_source_url", "=", source_url)]):
    raise RuntimeError("Source URL already exists in test copy")
if env.ref(first["id"], raise_if_not_found=False):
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
    result = wizard.execute_import(headers, headers, options, dryrun=True)
    print(json.dumps({"database": EXPECTED_DB, "sku": SKU, "result": result},
                     ensure_ascii=False, default=str))
    if result.get("messages"):
        raise RuntimeError("Odoo dry run returned messages; inspect result above")
finally:
    env.cr.rollback()
    env.invalidate_all()

after = Product.search_count([])
if after != before:
    raise RuntimeError(f"Dry run changed product count: {before} -> {after}")
print(f"Dry run passed; product count remains {after}.")
