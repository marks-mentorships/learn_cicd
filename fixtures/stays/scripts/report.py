"""Print revenue per city from a built warehouse.

Usage: python scripts/report.py path/to/stays.duckdb schema
"""

import sys

import duckdb


def main(path: str, schema: str) -> None:
    with duckdb.connect(path, read_only=True) as con:
        rows = con.execute(
            f"select city, revenue from {schema}.city_revenue order by city"
        ).fetchall()
    for city, revenue in rows:
        print(f"{city}: {revenue}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
