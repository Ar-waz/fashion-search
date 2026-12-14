"""Fashion search: one query, results from many clothing stores."""

from fashion_search.models import Product
from fashion_search.search import search

__all__ = ["Product", "search"]
__version__ = "0.1.0"
