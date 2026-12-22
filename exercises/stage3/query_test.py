# Exercise: Test a revenue query
#
# Goal: test PAID_REVENUE in stays/queries.py on a table you control.
#
# The query reads a table `bookings` with the columns city, amount and status.
# Only paid bookings count as revenue.
#
# Fill the in-memory table with a few rows, run the query, and compare the result
# with the numbers you worked out by hand. Choose the rows so that the test fails if:
#   - pending bookings are counted
#   - the query takes the largest amount instead of the sum
#
# Try it:
#     uv run cicd-lab query_test --variant bug_counts_pending
#     cd playground/query_test && pytest -q tests/test_queries.py
# Check it: press v in cicd-learn.

import duckdb
import pytest

from stays.queries import PAID_REVENUE


@pytest.fixture
def con():
    con = duckdb.connect()  # in memory, gone after the test
    con.execute("create table bookings (city text, amount integer, status text)")
    yield con
    con.close()


def test_paid_revenue(con):
    con.execute("insert into bookings values ('Hanoi', 100, 'paid')")
    # TODO: more rows, then compare with the answer you worked out
    assert con.execute(PAID_REVENUE).fetchall()
