import pytest

from stays.clean import clean_city


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Hanio", "Hanoi"),
        ("ha noi", "Hanoi"),
        ("  Hoi   An ", "Hoi An"),
        ("sa pa", "Sa Pa"),
        ("Da Nang", "Da Nang"),
    ],
)
def test_clean_city(raw, expected):
    assert clean_city(raw) == expected
