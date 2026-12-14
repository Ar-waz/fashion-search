"""H&M adapter.

Uses the JSON search API that www2.hm.com's own search page calls
(api.hm.com, whose robots.txt allows all crawling). The public website
itself sits behind bot protection, so we never scrape HTML.
"""

import json
import urllib.parse
import urllib.request
from typing import Any

from fashion_search.models import Product
from fashion_search.stores.base import Store

API_URL = "https://api.hm.com/search-services/v1/{market}/search/resultpage"
SITE_URL = "https://www2.hm.com"
USER_AGENT = "fashion-search/0.1"
PAGE_SIZE = 72  # the largest page size the API accepts (96+ returns 422)

# H&M article ids are a 7-digit product code followed by a 3-digit color code:
# 1353878009 and 1353878001 are the same sweatshirt in two colors.
PRODUCT_CODE_LENGTH = 7

# The API returns prices without a currency code, so it is fixed per market.
CURRENCIES = {
    "en_ca": "CAD",
    "en_us": "USD",
    "en_gb": "GBP",
}


class HM(Store):
    name = "H&M"

    def __init__(self, market: str = "en_ca", max_pages: int = 3, timeout: float = 10.0):
        if market not in CURRENCIES:
            raise ValueError(f"Unsupported H&M market {market!r}; choose from {sorted(CURRENCIES)}")
        self.market = market
        self.max_pages = max_pages
        self.timeout = timeout

    def search(self, query: str) -> list[Product]:
        items: list[dict[str, Any]] = []
        for page in range(1, self.max_pages + 1):
            data = self._fetch_page(query, page)
            items.extend(data.get("searchHits", {}).get("productList", []))
            if not data.get("pagination", {}).get("nextPageNum"):
                break
        return parse_items(items, currency=CURRENCIES[self.market])

    def _fetch_page(self, query: str, page: int) -> dict[str, Any]:
        params = urllib.parse.urlencode(
            {"touchPoint": "DESKTOP", "query": query, "page": page, "pageSize": PAGE_SIZE}
        )
        request = urllib.request.Request(
            f"{API_URL.format(market=self.market)}?{params}",
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.load(response)


def parse_items(items: list[dict[str, Any]], currency: str) -> list[Product]:
    """Convert H&M search hits into Products, one per item with all its colors.

    Keeps H&M's ranking order (by each item's first-ranked color).
    """
    groups: dict[str, list[tuple[dict[str, Any], float]]] = {}
    for item in items:
        if item.get("removed"):
            continue
        price = _current_price(item.get("prices", []))
        if price is None:
            continue
        groups.setdefault(item["id"][:PRODUCT_CODE_LENGTH], []).append((item, price))

    products = []
    for variants in groups.values():
        cheapest, price = min(variants, key=lambda v: v[1])
        colors = dict.fromkeys(v["colorName"] for v, _ in variants if v.get("colorName"))
        products.append(
            Product(
                store=HM.name,
                name=cheapest["productName"],
                price=price,
                currency=currency,
                url=urllib.parse.urljoin(SITE_URL, cheapest["url"]),
                image_url=cheapest.get("productImage"),
                colors=tuple(colors),
            )
        )
    return products


def _current_price(prices: list[dict[str, Any]]) -> float | None:
    """What the customer pays now: the sale ("red") price if any, else the regular ("white") one."""
    by_type = {p.get("priceType"): p.get("price") for p in prices}
    for price_type in ("redPrice", "whitePrice"):
        if by_type.get(price_type) is not None:
            return float(by_type[price_type])
    found = [float(p["price"]) for p in prices if p.get("price") is not None]
    return min(found) if found else None
