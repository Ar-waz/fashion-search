"""The interface every store adapter implements."""

from abc import ABC, abstractmethod

from fashion_search.models import Product


class Store(ABC):
    """A source of products for a search query.

    Subclasses set ``name`` and implement ``search``. They should return an
    empty list (not raise) when a query simply has no matches.
    """

    name: str

    @abstractmethod
    def search(self, query: str) -> list[Product]:
        """Return products matching ``query`` from this store."""
