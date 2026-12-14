from fashion_search.models import Product
from fashion_search.stores.base import Store


class Abercrombie(Store):
    name = "Abercrombie & Fitch"

    def search(self, query: str) -> list[Product]:
        # TODO: fetch and parse Abercrombie & Fitch search results.
        raise NotImplementedError
