"""Data models shared across stores."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    """A single clothing item returned by a store.

    Every store adapter must convert its own response format into this shape,
    so the rest of the app never needs to know which store a result came from.

    One Product is one item, not one color of it: a store's color variants are
    grouped, with ``colors`` listing them. ``price`` is the lowest price across
    those colors, and ``url``/``image_url`` point to that cheapest color.
    """

    store: str
    name: str
    price: float
    currency: str
    url: str
    image_url: str | None = None
    colors: tuple[str, ...] = ()
