import json
import re
from urllib.parse import urlsplit

from petsmart_adapter import JsonLdParser, extract_breadcrumbs, find_products


def product_id_from_url(url):
    match = re.search(r"/dp/(\d+)(?:/|$)", urlsplit(url).path)
    return match.group(1) if match else ""


def extract_chewy(html, expected_product_id):
    parser = JsonLdParser()
    parser.feed(html)
    expected_product_id = str(expected_product_id)
    breadcrumbs = extract_breadcrumbs(parser.scripts)

    for script in parser.scripts:
        data = json.loads(script)

        for product in find_products(data):
            offers = product.get("offers") or []
            if isinstance(offers, dict):
                offers = [offers]

            for offer in offers:
                if product_id_from_url(offer.get("url", "")) != expected_product_id:
                    continue
                if offer.get("price") is None:
                    raise ValueError("Sản phẩm Chewy không có giá bán")

                brand = product.get("brand") or ""
                if isinstance(brand, dict):
                    brand = brand.get("name") or ""

                image = product.get("image") or ""
                if isinstance(image, list):
                    image = image[0] if image else ""
                if isinstance(image, dict):
                    image = image.get("url") or image.get("contentUrl") or ""

                return {
                    "source_site": "Chewy",
                    "product_id_from_url": expected_product_id,
                    "site_sku": str(product.get("sku") or ""),
                    "name_en": product.get("name") or "",
                    "brand": brand,
                    "source_price": str(offer["price"]),
                    "source_currency": offer.get("priceCurrency") or "",
                    "image_url": image,
                    "source_url": offer["url"],
                    "breadcrumbs": breadcrumbs,
                }

    raise ValueError(
        f"Không tìm thấy offer Chewy cho /dp/{expected_product_id}"
    )
