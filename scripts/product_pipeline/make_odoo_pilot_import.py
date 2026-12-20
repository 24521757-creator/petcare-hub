"""Prepare an existing-product update pilot for an isolated Odoo copy only."""

import csv

from convert_preview import ROOT

DATA_DIR = ROOT / "docs" / "data_mapping"
SOURCE = DATA_DIR / "crawled_preview_DO_NOT_IMPORT.csv"
ID_MAP = DATA_DIR / "odoo_existing_ids_LOCAL.csv"
CATEGORY_ID_MAP = DATA_DIR / "odoo_public_category_ids_LOCAL.csv"
OUTPUT = DATA_DIR / "odoo_pilot_import_TEST_COPY_ONLY.csv"

# Only update fields with concrete values. Updating existing product attribute
# lines through the CSV importer appended duplicate value relations in the pilot.
FIELDS = (
    "id",
    "name",
    "default_code",
    "list_price",
    "public_categ_ids/.id",
    "petcare_source_price",
    "petcare_source_url",
    "petcare_source_currency",
    "petcare_exchange_rate",
    "petcare_source_weight",
)


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return reader.fieldnames, list(reader)


def main():
    id_fields, id_rows = read_csv(ID_MAP)
    if id_fields != ["default_code", "id"]:
        raise ValueError("File ID cục bộ phải có hai cột: default_code,id")
    id_by_sku = {row["default_code"]: row["id"] for row in id_rows}
    if len(id_by_sku) != len(id_rows) or not all(id_by_sku.values()):
        raise ValueError("File ID cục bộ có mã trùng hoặc ID trống")

    category_fields, category_rows = read_csv(CATEGORY_ID_MAP)
    if category_fields != ["category_path", "id"]:
        raise ValueError("File danh mục cục bộ phải có hai cột: category_path,id")
    category_ids = {row["category_path"]: row["id"] for row in category_rows}
    if len(category_ids) != len(category_rows) or not all(
        value.isdigit() for value in category_ids.values()
    ):
        raise ValueError("File danh mục cục bộ có đường dẫn trùng hoặc ID sai")

    source_fields, rows = read_csv(SOURCE)
    required_source_fields = set(FIELDS) - {"public_categ_ids/.id"}
    required_source_fields.add("public_categ_ids")
    if not rows or not required_source_fields.issubset(source_fields):
        raise ValueError("CSV xem trước thiếu dữ liệu hoặc cột cần thiết")

    products = [row for row in rows if row["default_code"]]
    if len(products) != len(id_by_sku):
        raise ValueError("Số sản phẩm trong bản xem trước khác file ID cục bộ")
    for row in products:
        sku = row["default_code"]
        if row["id"] != id_by_sku.get(sku):
            raise ValueError(f"ID Odoo không khớp cho {sku}")
        if row["public_categ_ids"] not in category_ids:
            raise ValueError(f"Chưa có ID danh mục cho {sku}")

    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        for row in products:
            output_row = {
                field: row[field] for field in FIELDS
                if field != "public_categ_ids/.id"
            }
            output_row["public_categ_ids/.id"] = category_ids[row["public_categ_ids"]]
            writer.writerow(output_row)

    print(f"Đã tạo {OUTPUT}: {len(products)} sản phẩm, {len(products)} dòng")
    print("Chỉ nhập thử trên bản sao cơ sở dữ liệu Odoo.")


if __name__ == "__main__":
    main()
