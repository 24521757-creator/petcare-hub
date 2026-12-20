import argparse
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from chewy_adapter import extract_chewy
from petsmart_adapter import extract_petsmart

parser = argparse.ArgumentParser()
parser.add_argument("--source", choices=("petsmart", "chewy"), required=True)
parser.add_argument("--id", required=True, help="SKU PetSmart hoặc ID /dp/ của Chewy")
parser.add_argument("--output", type=Path,
                    help="Ghi JSON UTF-8 trực tiếp để tránh lỗi mã hóa qua PowerShell pipe")

input_group = parser.add_mutually_exclusive_group(required=True)
input_group.add_argument("--url")
input_group.add_argument("--html-file", type=Path)

args = parser.parse_args()

if args.html_file:
    html = args.html_file.read_text(encoding="utf-8", errors="replace")
else:
    request = Request(args.url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urlopen(request, timeout=20) as response:
            html = response.read().decode("utf-8", errors="replace")
    except HTTPError as error:
        if error.code == 429:
            raise SystemExit("Nguồn đang giới hạn truy cập (HTTP 429); dừng lần chạy này")
        raise

if args.source == "petsmart":
    raw = extract_petsmart(html, args.id)
    source_product_id = raw["source_sku"]
    site_sku = raw["source_sku"]
else:
    raw = extract_chewy(html, args.id)
    source_product_id = raw["product_id_from_url"]
    site_sku = raw["site_sku"]

product = {
    "source_site": raw["source_site"],
    "source_product_id": source_product_id,
    "site_sku": site_sku,
    "name_en": raw["name_en"],
    "brand": raw["brand"],
    "source_price": raw["source_price"],
    "source_currency": raw["source_currency"],
    "image_url": raw["image_url"],
    "source_url": raw["source_url"],
    "breadcrumbs": raw["breadcrumbs"],
}

result = json.dumps(product, ensure_ascii=False, indent=2)
if args.output:
    args.output.write_text(result + "\n", encoding="utf-8")
    print(f"Đã ghi JSON UTF-8: {args.output}")
else:
    print(result)
