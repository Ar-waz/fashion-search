from fashion_search.models import Product
from fashion_search.stores.base import Store


class Zara(Store):
    name = "Zara"

    def search(self, query: str) -> list[Product]:
        # TODO: fetch and parse Zara search results.
        raise NotImplementedError
