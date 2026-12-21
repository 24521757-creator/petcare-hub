"""One-time acceptance import for SKU 5252899 on the mapping test copy only."""

import csv
import json
from pathlib import Path

EXPECTED_DB = "petcare_hub_mapping_test"
CSV_PATH = Path("/tmp/odoo_new_product_import_TEST_COPY_ONLY.csv")
SKU = "CRAWL-PETSMART-5252899"

if env.cr.dbname != EXPECTED_DB:
    raise RuntimeError(f"Refusing test import on {env.cr.dbname!r}")

with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    headers = reader.fieldnames or []
    rows = list(reader)

if len(rows) != 2 or rows[0].get("default_code") != SKU:
    raise RuntimeError("Unexpected CSV contents")

Product = env["product.template"]
if Product.search_count([("default_code", "=", SKU)]):
    raise RuntimeError("SKU already exists in test copy")
if Product.search_count([("petcare_source_url", "=", rows[0]["petcare_source_url"])]):
    raise RuntimeError("Source URL already exists in test copy")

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
    if len(product) != 1 or Product.search_count([]) != before + 1:
        raise RuntimeError("Product count or SKU after import is incorrect")
    if product.list_price != 1374750 or product.public_categ_ids.ids != [5]:
        raise RuntimeError("Price or website category after import is incorrect")
    lines = {
        str(line.attribute_id.name): [str(value.name) for value in line.value_ids]
        for line in product.attribute_line_ids
    }
    expected_lines = {
        "Loài thú cưng": ["Chó"],
        "Thương hiệu": ["Purina Pro Plan"],
    }
    if len(product.attribute_line_ids) != 2 or lines != expected_lines:
        raise RuntimeError(
            f"Imported attributes are incorrect: {lines!r}; "
            f"expected {expected_lines!r}; line count {len(product.attribute_line_ids)}"
        )

    env.cr.commit()
    print(json.dumps({
        "database": EXPECTED_DB,
        "count_before": before,
        "count_after": before + 1,
        "product_id": product.id,
        "sku": SKU,
        "price_vnd": product.list_price,
        "public_category_ids": product.public_categ_ids.ids,
        "attributes": lines,
    }, ensure_ascii=False))
except Exception:
    env.cr.rollback()
    raise
