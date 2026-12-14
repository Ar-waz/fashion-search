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

    store_width = max(len(p.store) for p in results)
    indent = " " * (len(f"{0:>8.2f} XXX  ") + store_width + 2)
    for p in results:
        print(f"{p.price:>8.2f} {p.currency}  {p.store:<{store_width}}  {p.name}")
        if len(p.colors) > 1:
            print(f"{indent}{len(p.colors)} colors: {', '.join(p.colors)}")
        elif p.colors:
            print(f"{indent}{p.colors[0]}")
        print(f"{indent}{p.url}")
    print(f"\n{len(results)} results")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
