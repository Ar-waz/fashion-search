"""Run one query against many stores and merge the results."""

import logging
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor

from fashion_search.models import Product
from fashion_search.relevance import matches
from fashion_search.stores import ALL_STORES, Store

log = logging.getLogger(__name__)


def _search_one(store: Store, query: str) -> list[Product]:
    try:
        return store.search(query)
    except NotImplementedError:
        log.debug("%s is not implemented yet", store.name)
    except Exception:
        # One broken store must never take down the whole search.
        log.exception("Search failed for %s", store.name)
    return []


def search(query: str, stores: Iterable[Store] | None = None) -> list[Product]:
    """Search every store in parallel and return all products, cheapest first."""
    query = query.strip()
    if not query:
        return []

    store_list = list(stores) if stores is not None else [cls() for cls in ALL_STORES]
    if not store_list:
        return []

    with ThreadPoolExecutor(max_workers=len(store_list)) as pool:
        batches = pool.map(lambda s: _search_one(s, query), store_list)

    # Store search engines are loose, so drop results that don't really match.
    products = [p for batch in batches for p in batch if matches(query, p.name)]
    return sorted(products, key=lambda p: p.price)
