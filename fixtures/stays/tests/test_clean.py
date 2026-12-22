from stays.clean import clean_city, parse_price


def test_clean_city_fixes_typo():
    assert clean_city("Hanio") == "Hanoi"


def test_parse_price_reads_decimal_comma():
    assert parse_price("12,5") == 12.5
