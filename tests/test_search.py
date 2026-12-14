from fashion_search import Product, search
from fashion_search.stores import Store


class FakeStore(Store):
    def __init__(self, name: str, products: list[Product]):
        self.name = name
        self._products = products

    def search(self, query: str) -> list[Product]:
        return self._products


class BrokenStore(Store):
    name = "Broken"

    def search(self, query: str) -> list[Product]:
        raise RuntimeError("site is down")


def product(store: str, price: float) -> Product:
    return Product(store=store, name="Quarter Zip", price=price, currency="USD", url="https://example.com")


def test_merges_results_from_all_stores_sorted_by_price():
    a = FakeStore("A", [product("A", 40.0)])
    b = FakeStore("B", [product("B", 25.0), product("B", 60.0)])

    results = search("quarter zip", stores=[a, b])

    assert [p.price for p in results] == [25.0, 40.0, 60.0]


def test_one_failing_store_does_not_break_search():
    ok = FakeStore("OK", [product("OK", 30.0)])

    results = search("quarter zip", stores=[ok, BrokenStore()])

    assert [p.store for p in results] == ["OK"]


def test_drops_results_that_do_not_match_the_query():
    loose = FakeStore(
        "Loose",
        [
            product("Loose", 30.0),
            Product(store="Loose", name="Rugby Sweatshirt", price=13.49, currency="CAD", url="https://example.com"),
        ],
    )

    assert [p.name for p in search("quarter zip", stores=[loose])] == ["Quarter Zip"]


def test_blank_query_returns_nothing():
    assert search("   ", stores=[FakeStore("A", [product("A", 10.0)])]) == []
