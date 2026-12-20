import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "addons" / "seed_data" / "products.json"
SKU = "LAB3-PETSMART-5252900"


class JsonLdParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.parts = []
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("type", "").lower() == "application/ld+json":
            self.inside = True
            self.parts = []

    def handle_data(self, data):
        if self.inside:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self.inside:
            self.scripts.append("".join(self.parts))
            self.inside = False


products = json.loads(DATA.read_text(encoding="utf-8"))
url = next(row["source_url"] for row in products if row["sku"] == SKU)
request = Request(url, headers={"User-Agent": "Mozilla/5.0"})

with urlopen(request, timeout=20) as response:
    html = response.read().decode("utf-8", errors="replace")

parser = JsonLdParser()
parser.feed(html)

print("Số khối JSON-LD:", len(parser.scripts))
for index, script in enumerate(parser.scripts, 1):
    data = json.loads(script)
    if isinstance(data, dict):
        print(index, "loại:", data.get("@type"), "trường:", list(data.keys()))
    else:
        print(index, "kiểu dữ liệu:", type(data).__name__)

print("\nChi tiết các khối Product:")
for index, script in enumerate(parser.scripts, 1):
    data = json.loads(script)
    if not isinstance(data, dict) or data.get("@type") != "Product":
        continue

    offers = data.get("offers") or {}
    if isinstance(offers, list):
        offers = offers[0] if offers else {}

    image = data.get("image") or ""
    if isinstance(image, list):
        image = image[0] if image else ""

    print(
        index,
        "sku:", data.get("sku"),
        "productID:", data.get("productID"),
        "giá:", offers.get("price") if isinstance(offers, dict) else "",
        "tiền tệ:", offers.get("priceCurrency") if isinstance(offers, dict) else "",
        "ảnh:", str(image)[:100],
    )