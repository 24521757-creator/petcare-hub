import json
from pathlib import Path

from odoo_client import OdooClient


OUTPUT = Path(__file__).with_name("orders_output.json")


def main():
    data = (
        json.loads(OUTPUT.read_text(encoding="utf-8"))
        if OUTPUT.exists()
        else {"exported_order_ids": [], "orders": []}
    )
    exported_ids = set(data["exported_order_ids"])
    client = OdooClient()

    orders = client.execute(
        "sale.order",
        "search_read",
        [[["state", "=", "sale"]]],
        {"fields": ["id", "name", "partner_id", "amount_total"]},
    )

    new_count = 0
    for order in orders:
        if order["id"] in exported_ids:
            continue

        lines = client.execute(
            "sale.order.line",
            "search_read",
            [[["order_id", "=", order["id"]], ["product_id", "!=", False]]],
            {"fields": ["product_id", "product_uom_qty", "price_unit", "price_subtotal"]},
        )

        customer = order["partner_id"]
        data["orders"].append({
            "order_id": order["id"],
            "order_code": order["name"],
            "customer": {"id": customer[0], "name": customer[1]},
            "total": order["amount_total"],
            "items": [
                {
                    "product_id": line["product_id"][0],
                    "product_name": line["product_id"][1],
                    "quantity": line["product_uom_qty"],
                    "unit_price": line["price_unit"],
                    "subtotal": line["price_subtotal"],
                }
                for line in lines
            ],
        })
        exported_ids.add(order["id"])
        new_count += 1

    if new_count:
        data["exported_order_ids"] = sorted(exported_ids)
        OUTPUT.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    print(f"Đã xuất {new_count} đơn mới. Tổng số đơn trong file: {len(data['orders'])}")


if __name__ == "__main__":
    main()