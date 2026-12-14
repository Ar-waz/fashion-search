import json
from pathlib import Path

import pytest

from fashion_search import Product
from fashion_search.stores.hm import HM, parse_items

# A trimmed real en_ca response for "quarter zip".
FIXTURE = Path(__file__).parent / "fixtures" / "hm_en_ca_quarter_zip.json"


@pytest.fixture
def response() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture
def items(response) -> list[dict]:
    return response["searchHits"]["productList"]


def by_name(products: list[Product]) -> dict[str, Product]:
    return {p.name: p for p in products}


def test_groups_colors_of_the_same_item(items):
    products = parse_items(items, currency="CAD")

    # 8 color listings -> 4 items, in H&M's ranking order.
    assert [p.name for p in products] == [
        "Loose Fit Half-Zip Sweatshirt",
        "Relaxed-Fit Half-Zip Sweatshirt",
        "Quick Dry Running Half Tights",
        "Rugby Sweatshirt",
    ]
    assert by_name(products)["Loose Fit Half-Zip Sweatshirt"].colors == ("Black", "Gray melange")


def test_group_shows_cheapest_color_and_lists_each_color_once(items):
    relaxed = by_name(parse_items(items, currency="CAD"))["Relaxed-Fit Half-Zip Sweatshirt"]

    # Two different articles are both called "Cream"; it is listed once.
    assert relaxed.colors == ("Red", "Cream", "Light gray melange")
    # Colors cost $41.99 or $39.99; show the cheapest and link to that color.
    assert relaxed.price == 39.99
    assert relaxed.url == "https://www2.hm.com/en_ca/productpage.1353878002.html"


def test_single_color_item(items):
    rugby = by_name(parse_items(items, currency="CAD"))["Rugby Sweatshirt"]

    assert rugby == Product(
        store="H&M",
        name="Rugby Sweatshirt",
        price=13.49,  # sale price, not the $14.99 regular price
        currency="CAD",
        url="https://www2.hm.com/en_ca/productpage.1361487002.html",
        image_url=rugby.image_url,
        colors=("Dark red",),
    )
    assert rugby.image_url.startswith("https://image.hm.com/")


def test_uses_regular_price_when_not_on_sale(items):
    rugby = next(i for i in items if i["id"] == "1361487002")
    rugby["prices"] = [p for p in rugby["prices"] if p["priceType"] == "whitePrice"]

    assert by_name(parse_items(items, currency="CAD"))["Rugby Sweatshirt"].price == 14.99


def test_skips_removed_and_priceless_listings(items):
    for item in items:
        if item["id"] == "1245648007":
            item["removed"] = True
        if item["id"] == "1361487002":
            item["prices"] = []

    products = by_name(parse_items(items, currency="CAD"))

    assert products["Loose Fit Half-Zip Sweatshirt"].colors == ("Gray melange",)
    assert "Rugby Sweatshirt" not in products


def test_no_hits_returns_empty_list():
    assert parse_items([], currency="CAD") == []


def test_search_fetches_every_page_and_groups_across_pages(monkeypatch, items):
    store = HM()
    pages = {
        1: {"pagination": {"currentPage": 1, "nextPageNum": 2}, "searchHits": {"productList": items[:4]}},
        2: {"pagination": {"currentPage": 2}, "searchHits": {"productList": items[4:]}},
    }
    requested = []

    def fake_fetch(query, page):
        requested.append(page)
        return pages[page]

    monkeypatch.setattr(store, "_fetch_page", fake_fetch)

    products = store.search("quarter zip")

    assert requested == [1, 2]
    # The Relaxed-Fit sweatshirt's colors are split across both pages.
    assert by_name(products)["Relaxed-Fit Half-Zip Sweatshirt"].colors == ("Red", "Cream", "Light gray melange")


def test_search_stops_at_max_pages(monkeypatch, items):
    store = HM(max_pages=2)
    requested = []

    def always_more(query, page):
        requested.append(page)
        return {"pagination": {"nextPageNum": page + 1}, "searchHits": {"productList": items}}

    monkeypatch.setattr(store, "_fetch_page", always_more)
    store.search("quarter zip")

    assert requested == [1, 2]


def test_defaults_to_canada():
    assert HM().market == "en_ca"


def test_currency_follows_market(monkeypatch, response):
    store = HM(market="en_gb")
    monkeypatch.setattr(store, "_fetch_page", lambda query, page: response)

    assert {p.currency for p in store.search("quarter zip")} == {"GBP"}


def test_rejects_unknown_market():
    with pytest.raises(ValueError):
        HM(market="xx_xx")
