"""Store adapters. Register new stores in ``ALL_STORES``."""

from fashion_search.stores.abercrombie import Abercrombie
from fashion_search.stores.base import Store
from fashion_search.stores.hm import HM
from fashion_search.stores.hollister import Hollister
from fashion_search.stores.zara import Zara

ALL_STORES: list[type[Store]] = [HM, Zara, Abercrombie, Hollister]

__all__ = ["ALL_STORES", "Store", "HM", "Zara", "Abercrombie", "Hollister"]
