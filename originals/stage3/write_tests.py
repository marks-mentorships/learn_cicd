# Exercise: Test the night counter
#
# Goal: write tests for count_nights in stays/clean.py that catch real bugs.
#
# The test below passes, but it also passes when the function is wrong.
# Write tests that check:
#   1. booking 44: check-in 2020-01-12, check-out 2020-01-17, is exactly 5 nights
#   2. a check-out on the same day as the check-in raises ValueError
#
# The verifier runs your tests on the correct code, then on two broken copies.
# They must pass on the first and fail on both of the others.
#
# Try it:
#     uv run cicd-lab write_tests --variant bug_nights_plus_one
#     cd playground/write_tests && pytest -q tests/test_nights.py
# Check it: press v in cicd-learn.

from datetime import date

from stays.clean import count_nights


def test_count_nights():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) > 0
