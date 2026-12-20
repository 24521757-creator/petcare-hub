import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "addons" / "seed_data"

FILES = ("products.json", "toys.json", "cat_catalog_extra.json")
REQUIRED = (
    "sku",
    "name",
    "source_price",
    "source_currency",
    "rate",
    "price_vnd_estimate",
    "source_url",
    "local_image",
)

seen_skus = Counter()

for filename in FILES:
    rows = json.loads((SEED / filename).read_text(encoding="utf-8"))
    missing = Counter()

    for row in rows:
        seen_skus[row.get("sku", "")] += 1
        for field in REQUIRED:
            if row.get(field) in (None, ""):
                missing[field] += 1

    print(f"{filename}: {len(rows)} sản phẩm")
    print("  Thiếu trường:", dict(missing) if missing else "không")

duplicates = [sku for sku, count in seen_skus.items() if sku and count > 1]
print("SKU trùng giữa các file:", duplicates[:10])
print("Tổng SKU trùng:", len(duplicates))