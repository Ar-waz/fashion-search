"""Data models shared across stores."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    """A single clothing item returned by a store.

    Every store adapter must convert its own response format into this shape,
    so the rest of the app never needs to know which store a result came from.
    """

    store: str
    name: str
    price: float
    currency: str
    url: str
    image_url: str | None = None
