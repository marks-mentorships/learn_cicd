# Exercise: One test, many cities
#
# Goal: test clean_city with a table of cases instead of copied tests.
#
# Turn the test into one parametrized test with at least 5 cases. The cases must
# cover: a typo with a capital letter (Hanio), extra spaces inside or around a
# name, a name in lower case, and a name that is already correct.
#
# The verifier runs your test on the correct code, then on three broken copies.
#
# Try it:
#     uv run cicd-lab parametrize --variant bug_city_spaces
#     cd playground/parametrize && pytest -q tests/test_cities.py
# Check it: press v in cicd-learn.

from stays.clean import clean_city


# TODO: one test, a table of cases
def test_clean_city():
    assert clean_city("hanio") == "Hanoi"
