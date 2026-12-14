# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

`fashion-search` is a Python portfolio project: a user searches for a clothing item (e.g. "quarter zip") and gets results from many stores (H&M, Zara, Abercrombie & Fitch, Hollister, ...) merged into one list.

## Layout

- `src/fashion_search/models.py`: `Product`, the one shape every store's results are converted into.
- `src/fashion_search/stores/`: one adapter per store, each subclassing `Store` from `base.py`. Registered in `ALL_STORES` in `stores/__init__.py`.
- `src/fashion_search/search.py`: `search(query, stores=None)` runs all stores in parallel, swallows per-store failures, and returns products sorted by price.
- `src/fashion_search/cli.py`: `fashion-search "<query>"` entry point.
- `tests/`: pytest. Tests use fake `Store` subclasses; they must never hit real store websites.

## Commands

```bash
pip install -e ".[dev]"   # install in editable mode with test deps
pytest                    # run tests
fashion-search "quarter zip"
```

## Conventions

- Python 3.11+, src layout, type hints on public functions.
- Store-specific logic stays inside that store's adapter. Nothing outside `stores/` should know about a particular store's HTML or API.
- Adapters return `[]` for "no matches" and raise for real errors; `search()` handles the errors so one broken store never breaks a search.
- When adding a store: create `stores/<store>.py`, add it to `ALL_STORES`, and add tests that run against saved sample responses, not the live site.
- Respect stores' terms of service and `robots.txt`; prefer official APIs or product feeds; rate-limit any HTTP requests.
- Keep dependencies minimal; add them to `pyproject.toml`.

## Status

- **H&M: done.** Calls the JSON API behind H&M's own search page (`api.hm.com/search-services/v1/{market}/search/resultpage`; its robots.txt allows all). The www2.hm.com website is bot-protected, so don't scrape its HTML. The API gives no currency code, so currency is mapped from the market (`CURRENCIES` in `hm.py`). Price is the sale `redPrice` when there is one, else `whitePrice`. Tests use `tests/fixtures/hm_search_quarter_zip.json`, a trimmed real response.
- Zara, Abercrombie & Fitch and Hollister are still stubs that raise `NotImplementedError`.
