"""Run by `odoo shell --shell-file` inside the isolated mapping test database.

The script deliberately uses Odoo's import dry-run and rolls back its own
transaction. It must never target the main PetCare database.
"""

import csv
import json
from pathlib import Path

EXPECTED_DB = "petcare_hub_mapping_test"
CSV_PATH = Path("/tmp/odoo_new_product_import_TEST_COPY_ONLY.csv")

if env.cr.dbname != EXPECTED_DB:
    raise RuntimeError(f"Refusing import test on {env.cr.dbname!r}")

with CSV_PATH.open(encoding="utf-8-sig", newline="") as file:
    reader = csv.DictReader(file)
    headers = reader.fieldnames or []
    rows = list(reader)

if len(rows) != 2 or rows[0].get("default_code") != "CRAWL-PETSMART-5252899":
    raise RuntimeError("Unexpected import file contents")

sku = rows[0]["default_code"]
source_url = rows[0]["petcare_source_url"]
already = env["product.template"].search([
    "|", ("default_code", "=", sku), ("petcare_source_url", "=", source_url)
])
if already:
    raise RuntimeError(f"Product already exists in test DB: {already.ids}")

before = env["product.template"].search_count([])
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
    print(json.dumps({"database": EXPECTED_DB, "sku": sku, "result": result},
                     ensure_ascii=False, default=str))
    if result.get("messages"):
        raise RuntimeError("Odoo dry run returned messages; inspect result above")
finally:
    env.cr.rollback()
    env.invalidate_all()

after = env["product.template"].search_count([])
if after != before:
    raise RuntimeError(f"Dry run changed product count: {before} -> {after}")
print(f"Dry run passed; product count remains {after}.")
