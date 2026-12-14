from fashion_search.models import Product
from fashion_search.stores.base import Store


class Hollister(Store):
    name = "Hollister"

    def search(self, query: str) -> list[Product]:
        # TODO: fetch and parse Hollister search results.
        raise NotImplementedError
