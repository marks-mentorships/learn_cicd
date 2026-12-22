"""Smoke test: is this warehouse file good enough to show people?

Usage: python scripts/smoke_test.py path/to/stays.duckdb
"""

import sys

import duckdb


def main(path: str) -> int:
    with duckdb.connect(path, read_only=True) as con:
        cities, revenue = con.execute(
            "select count(*), coalesce(sum(revenue), 0) from prod.city_revenue"
        ).fetchone()
    print(f"{cities} cities, revenue {revenue}")
    if cities == 0 or revenue <= 0:
        print("smoke test failed: city_revenue is empty")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
