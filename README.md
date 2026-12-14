# fashion-search

Search for a clothing item once and see matching results from many stores side by side.

Type something like **"quarter zip"** and get products from H&M, Zara, Abercrombie & Fitch, Hollister and more, merged into one list sorted by price, so you don't have to open a tab for every store.

## Why

Shopping for one specific item means repeating the same search on several sites, each with its own layout, filters and sizing. This project puts one search box in front of all of them and returns results in a single, consistent format.

## How it works

```
query ──► search() ──┬──► H&M adapter        ──┐
                     ├──► Zara adapter       ──┤
                     ├──► Abercrombie adapter──┼──► merge + sort ──► results
                     └──► Hollister adapter  ──┘
```

- Each store has an **adapter** (`src/fashion_search/stores/`) that knows how to search that one store and convert its results into a common `Product` (store, name, price, currency, url, image).
- `search()` calls all adapters **in parallel**, so the total wait is about as long as the slowest store, not the sum of all of them.
- A store that fails or times out is logged and skipped; it never breaks the whole search.
- Each item appears once, with all its colors listed, rather than once per color.
- Store search engines are loose (searching "quarter zip" on H&M also returns polo shirts and sweatsuits), so results whose name doesn't actually match the query are filtered out. Equivalent wordings like "quarter zip", "half-zip" and "1/4 zip" count as the same thing.
- Prices are in CAD from each store's Canadian site.

Adding a new store means writing one adapter class and adding it to `ALL_STORES`.

## Project structure

```
fashion-search/
├── src/fashion_search/
│   ├── models.py        # Product dataclass shared by every store
│   ├── search.py        # Runs all stores in parallel and merges results
│   ├── relevance.py     # Filters out results that don't match the query
│   ├── cli.py           # Command-line entry point
│   └── stores/
│       ├── base.py      # Store interface
│       ├── hm.py
│       ├── zara.py
│       ├── abercrombie.py
│       └── hollister.py
├── tests/
└── pyproject.toml
```

## Getting started

Requires Python 3.11+.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

pytest                           # run the tests
fashion-search "quarter zip"     # run a search
```

Only H&M is implemented so far; the other stores are stubs and return no results yet.

## Roadmap

- [x] H&M adapter
- [ ] Zara, Abercrombie & Fitch and Hollister adapters
- [ ] Normalise prices across currencies
- [ ] Cache results to avoid hitting stores repeatedly
- [ ] Filters: price range, size, colour, gender
- [ ] Web UI (FastAPI backend + simple frontend)
- [ ] More stores

## A note on data sources

Where a store offers an official API or affiliate product feed, use it. If scraping public pages instead, respect each site's terms of service and `robots.txt`, rate-limit requests, and keep this a personal / educational project.

## License

MIT
