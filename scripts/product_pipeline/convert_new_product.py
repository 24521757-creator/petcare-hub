"""Map a genuinely new crawled product to an Odoo CSV for a test database.

The committed preview is portable. The import CSV contains database-specific
numeric category/attribute IDs and is deliberately ignored by Git.
"""

import argparse
import base64
import csv
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "docs" / "data_mapping"
PIPELINE_DIR = ROOT / "scripts" / "product_pipeline"
TEMPLATE = DATA_DIR / "odoo_product_import_template.csv"
RULES = PIPELINE_DIR / "live_category_map.json"
SEED = ROOT / "addons" / "seed_data"
IMAGE_DIR = SEED / "images"

IMPORT_FIELDS = (
    "id", "name", "default_code", "list_price", "public_categ_ids/.id",
    "image_1920",
    "petcare_source_price", "petcare_source_url", "petcare_source_currency",
    "petcare_exchange_rate", "petcare_source_weight",
    "attribute_line_ids/attribute_id",
    "attribute_line_ids/value_ids/.id",
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return reader.fieldnames, list(reader)


def read_local_ids(path, key_field):
    headers, rows = read_csv(path)
    if headers != [key_field, "id"]:
        raise ValueError(f"Sai cấu trúc file ID: {path}")
    result = {}
    for row in rows:
        key, value = row[key_field].strip(), row["id"].strip()
        if not key or not value.isdigit() or key in result:
            raise ValueError(f"ID trống, sai hoặc trùng trong {path}: {row}")
        result[key] = value
    return result


def map_category(raw):
    matches = [
        rule for rule in json.loads(RULES.read_text(encoding="utf-8"))
        if rule["source_site"] == raw["source_site"]
        and raw["breadcrumbs"][:len(rule["breadcrumb_prefix"])]
        == rule["breadcrumb_prefix"]
    ]
    if len(matches) != 1:
        raise ValueError(
            f"Cần xác nhận mapping danh mục cho {raw['source_site']}: "
            f"{raw['breadcrumbs']}"
        )
    return matches[0]


def validate_raw(raw):
    source = raw.get("source_site")
    source_id = str(raw.get("source_product_id") or "")
    if source not in ("PetSmart", "Chewy") or not source_id.isdigit():
        raise ValueError("Nguồn hoặc mã nguồn chưa hợp lệ")
    if not raw.get("name_en") or not raw.get("breadcrumbs"):
        raise ValueError("Thiếu tên hoặc breadcrumb để mapping")
    if raw.get("source_currency") != "USD":
        raise ValueError("Converter này chỉ hỗ trợ giá nguồn USD")
    host = (urlsplit(raw.get("source_url") or "").hostname or "").lower()
    expected_host = "petsmart.com" if source == "PetSmart" else "chewy.com"
    if host not in (expected_host, "www." + expected_host):
        raise ValueError("URL nguồn không khớp website đã chọn")
    # PetSmart may use a page number in its URL that differs from JSON-LD SKU.
    if source == "Chewy" and not urlsplit(raw["source_url"]).path.endswith(
        "/dp/" + source_id
    ):
        raise ValueError("ID Chewy không khớp URL")
    try:
        price = Decimal(str(raw["source_price"]))
    except (KeyError, InvalidOperation) as error:
        raise ValueError("Giá nguồn không hợp lệ") from error
    if not price.is_finite() or price <= 0:
        raise ValueError("Giá nguồn phải lớn hơn 0")
    return source, source_id, price


def load_reviewed(path, raw):
    if not path:
        return {}, ""
    reviewed = json.loads(path.read_text(encoding="utf-8-sig"))
    if (reviewed.get("source_site") != raw["source_site"]
            or str(reviewed.get("source_product_id")) != str(raw["source_product_id"])):
        raise ValueError("File đã duyệt không khớp nguồn hoặc SKU của JSON crawl")
    for field in ("name_vi", "source_weight", "local_image", "evidence_url",
                  "image_source_url"):
        if not str(reviewed.get(field) or "").strip():
            raise ValueError(f"File đã duyệt thiếu {field}")
    evidence_url = urlsplit(reviewed["evidence_url"])
    source_url = urlsplit(raw["source_url"])
    if (evidence_url.hostname, evidence_url.path) != (source_url.hostname, source_url.path):
        raise ValueError("URL bằng chứng không khớp URL sản phẩm đã crawl")
    image_source_url = urlsplit(reviewed["image_source_url"])
    raw_image_url = urlsplit(raw["image_url"])
    if (image_source_url.hostname, image_source_url.path) != (raw_image_url.hostname, raw_image_url.path):
        raise ValueError("URL ảnh đã tải không khớp ảnh trong JSON crawl")
    filename = reviewed["local_image"]
    if Path(filename).name != filename or filename in (".", ".."):
        raise ValueError("Tên ảnh phải là tên tệp trong thư mục seed_data/images")
    image_path = IMAGE_DIR / filename
    if not image_path.is_file():
        raise ValueError(f"Không tìm thấy ảnh đã duyệt: {image_path}")
    image_bytes = image_path.read_bytes()
    if not (image_bytes.startswith(b"\xff\xd8\xff")
            or image_bytes.startswith(b"\x89PNG\r\n\x1a\n")
            or image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP"):
        raise ValueError("Ảnh đã duyệt không phải JPEG, PNG hoặc WebP")
    if len(image_bytes) > 5_000_000:
        raise ValueError("Ảnh đã duyệt quá 5 MB")
    return reviewed, base64.b64encode(image_bytes).decode("ascii")


def matches_source_id(old_sku, old_url, source, source_id):
    host = (urlsplit(old_url).hostname or "").lower()
    if source == "PetSmart":
        return host.endswith("petsmart.com") and old_sku.endswith("-" + source_id)
    return (host.endswith("chewy.com")
            and urlsplit(old_url).path.rstrip("/").endswith("/dp/" + source_id))


def check_existing_skus(sku, source, source_id, source_url, existing_export=None,
                        expected_existing_count=None, announce=True):
    for filename in ("products.json", "toys.json", "cat_catalog_extra.json"):
        for product in json.loads((SEED / filename).read_text(encoding="utf-8")):
            old_sku = product.get("sku") or ""
            if old_sku == sku:
                raise ValueError(f"SKU đã có trong {filename}: {sku}")
            old_url = product.get("source_url") or ""
            if old_url.rstrip("/") == source_url.rstrip("/"):
                raise ValueError(f"URL nguồn đã có trong {filename}: {old_url}")
            if matches_source_id(old_sku, old_url, source, source_id):
                raise ValueError(f"Mã nguồn đã có trong {filename}: {source_id}")
    if existing_export:
        headers, rows = read_csv(existing_export)
        expected_headers = ["Tên", "Tham chiếu nội bộ", "URL nguồn tham khảo"]
        if headers != expected_headers:
            raise ValueError(f"CSV Odoo cần đúng các cột {expected_headers}")
        if expected_existing_count is not None and len(rows) != expected_existing_count:
            raise ValueError(
                f"CSV Odoo có {len(rows)} dòng, kỳ vọng {expected_existing_count}; "
                "có thể mới xuất một trang"
            )
        seen_skus, seen_urls = set(), set()
        for row in rows:
            old_sku = row["Tham chiếu nội bộ"].strip()
            old_url = row["URL nguồn tham khảo"].strip()
            if old_sku:
                if old_sku in seen_skus:
                    raise ValueError(f"CSV Odoo có SKU trùng: {old_sku}")
                seen_skus.add(old_sku)
            if old_url:
                if old_url in seen_urls:
                    raise ValueError(f"CSV Odoo có URL trùng: {old_url}")
                seen_urls.add(old_url)
            if old_sku == sku or old_url.rstrip("/") == source_url.rstrip("/"):
                raise ValueError(f"Sản phẩm đã có trên Odoo Render: {old_sku or old_url}")
            if matches_source_id(old_sku, old_url, source, source_id):
                raise ValueError(f"Mã nguồn đã có trên Odoo Render: {source_id}")
        if announce:
            print(f"Đã kiểm tra {len(rows)} bản ghi xuất từ Odoo: không trùng SKU/URL nguồn")
    local_ids = DATA_DIR / "odoo_existing_ids_LOCAL.csv"
    if local_ids.exists():
        headers, rows = read_csv(local_ids)
        if headers != ["default_code", "id"]:
            raise ValueError("File SKU đã có tại chỗ sai cấu trúc")
        if any(row["default_code"] == sku for row in rows):
            raise ValueError(f"SKU đã có trong file ID Odoo tại chỗ: {sku}")


def write_rows(path, fields, rows):
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--reviewed", type=Path,
                        help="Tên Việt, quy cách và ảnh đã kiểm tra từ nguồn")
    parser.add_argument("--rate", type=Decimal, required=True,
                        help="Tỷ lệ USD/VND giả định cho bản thử; không phải tỷ giá hiện hành")
    parser.add_argument("--preview", type=Path, required=True)
    parser.add_argument("--import-csv", type=Path, required=True)
    parser.add_argument("--category-ids", type=Path,
                        default=DATA_DIR / "odoo_public_category_ids_LOCAL.csv")
    parser.add_argument("--attribute-ids", type=Path,
                        default=DATA_DIR / "odoo_attribute_value_ids_LOCAL.csv")
    parser.add_argument("--existing-export", type=Path,
                        help="CSV 3 cột xuất toàn bộ sản phẩm từ Odoo dùng chung")
    parser.add_argument("--expected-existing-count", type=int,
                        help="Số dòng kỳ vọng để phát hiện xuất thiếu trang")
    args = parser.parse_args()

    if not args.rate.is_finite() or args.rate <= 0:
        raise ValueError("Tỷ lệ quy đổi phải lớn hơn 0")
    raw = json.loads(args.raw.read_text(encoding="utf-8-sig"))
    source, source_id, source_price = validate_raw(raw)
    reviewed, image_data = load_reviewed(args.reviewed, raw)
    category = map_category(raw)
    sku = f"CRAWL-{source.upper()}-{source_id}"
    if args.expected_existing_count is not None and not args.existing_export:
        parser.error("--expected-existing-count cần --existing-export")
    if not args.existing_export:
        print("Chưa đối chiếu CSV Odoo dùng chung; chỉ kiểm tra bộ seed cục bộ.")
    check_existing_skus(
        sku, source, source_id, raw["source_url"], args.existing_export,
        args.expected_existing_count,
    )
    external_id = f"petcare_crawl.{source.lower()}_{source_id}"
    vnd = (source_price * args.rate).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

    category_ids = read_local_ids(args.category_ids, "category_path")
    attribute_ids = read_local_ids(args.attribute_ids, "value_display")
    category_id = category_ids.get(category["public_category"])
    if not category_id:
        raise ValueError("Chưa có ID danh mục trong Odoo bản sao")
    attributes = [("Loài thú cưng", category["species"])]
    if raw.get("brand"):
        attributes.append(("Thương hiệu", raw["brand"].strip()))
    if reviewed:
        attributes.append(("Quy cách", reviewed["source_weight"].strip()))
    for name, value in attributes:
        if f"{name}: {value}" not in attribute_ids:
            raise ValueError(f"Chưa có ID giá trị thuộc tính: {name}: {value}")

    with TEMPLATE.open(encoding="utf-8-sig", newline="") as file:
        preview_fields = next(csv.reader(file))
    preview = {field: "" for field in preview_fields}
    preview.update({
        "id": external_id,
        "name": reviewed["name_vi"].strip() if reviewed else raw["name_en"].strip(),
        "default_code": sku,
        "list_price": str(vnd),
        "public_categ_ids": category["public_category"],
        "image_1920": reviewed.get("local_image", ""),
        "petcare_source_price": str(source_price),
        "petcare_source_url": raw["source_url"],
        "petcare_source_currency": "USD",
        "petcare_exchange_rate": str(args.rate),
        "petcare_source_weight": reviewed.get("source_weight", ""),
    })
    preview_rows = []
    import_rows = []
    for index, (name, value) in enumerate(attributes):
        preview_row = preview.copy() if index == 0 else dict.fromkeys(preview_fields, "")
        preview_row["attribute_line_ids/attribute_id"] = name
        preview_row["attribute_line_ids/value_ids"] = f"{name}: {value}"
        preview_rows.append(preview_row)

        import_row = dict.fromkeys(IMPORT_FIELDS, "")
        if index == 0:
            for field in ("id", "name", "default_code", "list_price",
                          "petcare_source_price", "petcare_source_url",
                          "petcare_source_currency", "petcare_exchange_rate",
                          "petcare_source_weight"):
                import_row[field] = preview[field]
            import_row["public_categ_ids/.id"] = category_id
            import_row["image_1920"] = image_data
        import_row["attribute_line_ids/attribute_id"] = name
        import_row["attribute_line_ids/value_ids/.id"] = attribute_ids[f"{name}: {value}"]
        import_rows.append(import_row)

    write_rows(args.preview, preview_fields, preview_rows)
    write_rows(args.import_csv, IMPORT_FIELDS, import_rows)
    print(f"Nguồn: {source} {source_id}; SKU mới: {sku}")
    print(f"Danh mục: {category['public_category']} (ID cục bộ {category_id})")
    print(f"Giá: {source_price} USD × {args.rate} = {vnd} VND (tỷ lệ mẫu)")
    if reviewed:
        print(f"Đã duyệt tên Việt, quy cách {reviewed['source_weight']} và ảnh {reviewed['local_image']}.")
    else:
        print("Chưa có bằng chứng quy cách hoặc ảnh tải về: để trống các trường đó.")
    print(f"Xem trước: {args.preview}")
    print(f"CSV chỉ nhập vào bản sao: {args.import_csv}")
    print("Trước mọi lần nhập, kiểm tra trùng trực tiếp trên database đích.")


if __name__ == "__main__":
    main()
