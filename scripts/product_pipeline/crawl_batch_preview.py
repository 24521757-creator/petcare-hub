"""Crawl a small multi-page product batch and produce review-only outputs.

The manifest names known seed products as source pages and lists new variant
SKUs expected in their JSON-LD. No Odoo import is performed here.
"""

import argparse
import csv
import json
import time
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

from convert_new_product import check_existing_skus, map_category, validate_raw
from crawl_product import extract_product, fetch_html

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "addons" / "seed_data"
PREVIEW_FIELDS = (
    "source_product_id", "sku_proposed", "name_en", "name_vi", "brand",
    "source_price_usd", "price_vnd_reference", "public_category",
    "source_weight", "local_image", "source_url", "image_url",
    "source_page_url", "review_status",
)


def seed_index():
    result = {}
    for filename in ("products.json", "toys.json", "cat_catalog_extra.json"):
        for row in json.loads((SEED / filename).read_text(encoding="utf-8")):
            sku = row.get("sku")
            if not sku or sku in result:
                raise ValueError(f"SKU seed trống hoặc trùng: {sku!r}")
            result[sku] = row
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--existing-export", type=Path, required=True)
    parser.add_argument("--expected-existing-count", type=int, required=True)
    parser.add_argument("--rate", type=Decimal, required=True,
                        help="Tỷ lệ USD/VND mẫu của đồ án, không phải tỷ giá hiện hành")
    parser.add_argument("--out-json", type=Path, required=True)
    parser.add_argument("--out-preview", type=Path, required=True)
    args = parser.parse_args()
    if not args.rate.is_finite() or args.rate <= 0:
        raise ValueError("Tỷ lệ mẫu phải lớn hơn 0")

    groups = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
    if not isinstance(groups, list) or not groups:
        raise ValueError("Manifest cần ít nhất một trang nguồn")
    seeds = seed_index()
    seen_ids = set()
    seen_urls = set()
    products = []
    preview = []

    for group_index, group in enumerate(groups):
        source = group.get("source")
        seed_sku = group.get("seed_sku")
        candidate_skus = group.get("candidate_skus")
        if source not in ("petsmart", "chewy") or seed_sku not in seeds:
            raise ValueError(f"Nguồn hoặc seed SKU không hợp lệ: {group!r}")
        if not isinstance(candidate_skus, list) or not candidate_skus:
            raise ValueError(f"Thiếu danh sách SKU mới: {seed_sku}")
        source_page = seeds[seed_sku].get("source_url") or ""
        host = (urlsplit(source_page).hostname or "").lower()
        expected_host = "petsmart.com" if source == "petsmart" else "chewy.com"
        if host not in (expected_host, "www." + expected_host):
            raise ValueError(f"URL seed không khớp nguồn: {seed_sku}")

        if group_index:
            time.sleep(1)
        html = fetch_html(source_page)
        fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        for candidate_sku in candidate_skus:
            candidate_sku = str(candidate_sku)
            if not candidate_sku.isdigit() or (source, candidate_sku) in seen_ids:
                raise ValueError(f"SKU ứng viên sai hoặc trùng trong manifest: {candidate_sku}")
            raw = extract_product(source, candidate_sku, html)
            source_site, source_id, source_price = validate_raw(raw)
            if source_id != candidate_sku:
                raise ValueError(f"ID JSON-LD không khớp manifest: {candidate_sku}")
            category = map_category(raw)
            sku = f"CRAWL-{source_site.upper()}-{source_id}"
            check_existing_skus(
                sku, source_site, source_id, raw["source_url"],
                args.existing_export, args.expected_existing_count,
                announce=False,
            )
            if raw["source_url"] in seen_urls:
                raise ValueError(f"URL ứng viên trùng trong lô: {raw['source_url']}")
            seen_ids.add((source, candidate_sku))
            seen_urls.add(raw["source_url"])
            raw["source_page_url"] = source_page
            raw["retrieved_at_utc"] = fetched_at
            products.append(raw)
            vnd = (source_price * args.rate).quantize(
                Decimal("1"), rounding=ROUND_HALF_UP,
            )
            preview.append({
                "source_product_id": source_id,
                "sku_proposed": sku,
                "name_en": raw["name_en"],
                "name_vi": "",
                "brand": raw["brand"],
                "source_price_usd": str(source_price),
                "price_vnd_reference": str(vnd),
                "public_category": category["public_category"],
                "source_weight": "",
                "local_image": "",
                "source_url": raw["source_url"],
                "image_url": raw["image_url"],
                "source_page_url": source_page,
                "review_status": "REVIEW_REQUIRED",
            })
        print(f"{seed_sku}: lấy {len(candidate_skus)} SKU ứng viên")

    args.out_json.write_text(
        json.dumps(products, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    with args.out_preview.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=PREVIEW_FIELDS)
        writer.writeheader()
        writer.writerows(preview)
    print(f"Đã kiểm tra trùng với {len(seeds)} SKU seed và {args.expected_existing_count} bản ghi Odoo")
    print(f"Đã tạo {len(products)} bản ghi crawl: {args.out_json}")
    print(f"CSV cần duyệt, KHÔNG NHẬP ODOO: {args.out_preview}")


if __name__ == "__main__":
    main()
