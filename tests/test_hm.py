import json
from pathlib import Path

import pytest

from fashion_search import Product
from fashion_search.stores.hm import HM, parse_results

FIXTURE = Path(__file__).parent / "fixtures" / "hm_search_quarter_zip.json"


@pytest.fixture
def response() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def test_parses_real_response(response):
    products = parse_results(response, currency="USD")

    assert len(products) == 3
    assert products[0] == Product(
        store="H&M",
        name="Loose Fit Half-Zip Sweatshirt",
        price=33.99,  # sale price, not the $39.99 regular price
        currency="USD",
        url="https://www2.hm.com/en_us/productpage.1245648007.html",
        image_url="https://image.hm.com/assets/hm/da/29/da29f6c6eb564628797cddb554dc96cb8377650e.jpg",
    )


def test_uses_regular_price_when_not_on_sale(response):
    item = response["searchHits"]["productList"][0]
    item["prices"] = [p for p in item["prices"] if p["priceType"] == "whitePrice"]

    assert parse_results(response, currency="USD")[0].price == 39.99


def test_skips_removed_and_priceless_items(response):
    items = response["searchHits"]["productList"]
    items[0]["removed"] = True
    items[1]["prices"] = []

    assert [p.url for p in parse_results(response, currency="USD")] == [
        "https://www2.hm.com/en_us/productpage.1245648005.html"
    ]


def test_no_hits_returns_empty_list():
    assert parse_results({"searchHits": {"productList": []}}, currency="USD") == []


def test_search_uses_fetched_data(monkeypatch, response):
    store = HM(market="en_gb")
    monkeypatch.setattr(store, "_fetch", lambda query: response)

    products = store.search("quarter zip")

    assert {p.currency for p in products} == {"GBP"}


def test_rejects_unknown_market():
    with pytest.raises(ValueError):
        HM(market="xx_xx")
