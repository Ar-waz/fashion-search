from fashion_search.models import Product
from fashion_search.stores.base import Store


class HM(Store):
    name = "H&M"

    def search(self, query: str) -> list[Product]:
        # TODO: fetch and parse H&M search results.
        raise NotImplementedError
