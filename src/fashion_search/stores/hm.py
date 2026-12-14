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

# The API returns prices without a currency code, so it is fixed per market.
CURRENCIES = {
    "en_us": "USD",
    "en_gb": "GBP",
}


class HM(Store):
    name = "H&M"

    def __init__(self, market: str = "en_us", limit: int = 36, timeout: float = 10.0):
        if market not in CURRENCIES:
            raise ValueError(f"Unsupported H&M market {market!r}; choose from {sorted(CURRENCIES)}")
        self.market = market
        self.limit = limit
        self.timeout = timeout

    def search(self, query: str) -> list[Product]:
        return parse_results(self._fetch(query), currency=CURRENCIES[self.market])

    def _fetch(self, query: str) -> dict[str, Any]:
        params = urllib.parse.urlencode(
            {"touchPoint": "DESKTOP", "query": query, "page": 1, "pageSize": self.limit}
        )
        request = urllib.request.Request(
            f"{API_URL.format(market=self.market)}?{params}",
            headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            return json.load(response)


def parse_results(data: dict[str, Any], currency: str) -> list[Product]:
    """Convert an H&M search API response into Products."""
    products = []
    for item in data.get("searchHits", {}).get("productList", []):
        if item.get("removed"):
            continue
        price = _current_price(item.get("prices", []))
        if price is None:
            continue
        products.append(
            Product(
                store=HM.name,
                name=item["productName"],
                price=price,
                currency=currency,
                url=urllib.parse.urljoin(SITE_URL, item["url"]),
                image_url=item.get("productImage"),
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
