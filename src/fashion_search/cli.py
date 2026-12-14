"""Command-line entry point: ``fashion-search "quarter zip"``."""

import argparse

from fashion_search.search import search


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Search clothing across many stores.")
    parser.add_argument("query", help='what to look for, e.g. "quarter zip"')
    args = parser.parse_args(argv)

    results = search(args.query)
    if not results:
        print(f"No results for {args.query!r}.")
        return 0

    for p in results:
        print(f"{p.price:>8.2f} {p.currency}  {p.store:<20}  {p.name}\n{'':>34}{p.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
