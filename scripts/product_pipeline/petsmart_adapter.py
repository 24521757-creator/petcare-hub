import json
from html.parser import HTMLParser


class JsonLdParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.parts = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        kind = dict(attrs).get("type") or ""
        if tag == "script" and kind.lower() == "application/ld+json":
            self.inside = True
            self.parts = []

    def handle_data(self, data):
        if self.inside:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.inside:
            self.scripts.append("".join(self.parts))
            self.inside = False


def find_products(value):
    if isinstance(value, list):
        for item in value:
            yield from find_products(item)
    elif isinstance(value, dict):
        kind = value.get("@type")
        if kind == "Product" or isinstance(kind, list) and "Product" in kind:
            yield value
        for item in value.values():
            yield from find_products(item)


def find_breadcrumbs(value):
    if isinstance(value, list):
        for item in value:
            yield from find_breadcrumbs(item)
    elif isinstance(value, dict):
        kind = value.get("@type")
        if kind == "BreadcrumbList" or isinstance(kind, list) and "BreadcrumbList" in kind:
            elements = value.get("itemListElement") or []
            ordered = sorted(elements, key=lambda item: int(item.get("position", 0)))
            names = []
            for element in ordered:
                item = element.get("item") or {}
                name = element.get("name") or (item.get("name") if isinstance(item, dict) else "")
                if name:
                    names.append(name.strip())
            if names:
                yield names
        for item in value.values():
            yield from find_breadcrumbs(item)


def extract_breadcrumbs(scripts):
    for script in scripts:
        for names in find_breadcrumbs(json.loads(script)):
            return names
    return []


def extract_petsmart(html, expected_sku):
    parser = JsonLdParser()
    parser.feed(html)
    expected_sku = str(expected_sku)
    breadcrumbs = extract_breadcrumbs(parser.scripts)

    for script in parser.scripts:
        data = json.loads(script)
        for product in find_products(data):
            if str(product.get("sku")) != expected_sku:
                continue

            offers = product.get("offers") or {}
            if isinstance(offers, list):
                matching = [
                    offer for offer in offers
                    if str(offer.get("sku")) == expected_sku
                ]
                if matching:
                    offers = matching[0]
                elif len(offers) == 1:
                    offers = offers[0]
                else:
                    raise ValueError("Không xác định được giá cho SKU")

            if not isinstance(offers, dict) or offers.get("price") is None:
                raise ValueError("SKU không có giá trong JSON-LD")

            brand = product.get("brand") or ""
            if isinstance(brand, dict):
                brand = brand.get("name") or ""

            image = product.get("image") or ""
            if isinstance(image, list):
                image = image[0] if image else ""
            if isinstance(image, dict):
                image = image.get("url") or image.get("contentUrl") or ""

            return {
                "source_site": "PetSmart",
                "source_sku": expected_sku,
                "name_en": product.get("name") or "",
                "brand": brand,
                "source_price": str(offers["price"]),
                "source_currency": offers.get("priceCurrency") or "",
                "image_url": image,
                "source_url": product.get("url") or "",
                "breadcrumbs": breadcrumbs,
            }

    raise ValueError(f"Không tìm thấy Product có SKU {expected_sku}")
