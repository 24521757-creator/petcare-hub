import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
SEED = ROOT / "addons" / "seed_data"

SAMPLES = (
    ("PetSmart", "products.json", "LAB3-PETSMART-5252900"),
    ("Chewy", "toys.json", "TOY-CHEWY-126531"),
)

for site, filename, sku in SAMPLES:
    rows = json.loads((SEED / filename).read_text(encoding="utf-8"))
    product = next(row for row in rows if row["sku"] == sku)
    request = Request(
        product["source_url"],
        headers={"User-Agent": "Mozilla/5.0"},
    )

    try:
        with urlopen(request, timeout=20) as response:
            html = response.read()
            print(
                site,
                "HTTP", response.status,
                "bytes", len(html),
                "JSON-LD", b"application/ld+json" in html.lower(),
            )
    except (HTTPError, URLError, TimeoutError) as error:
        print(site, "không đọc được:", error)