from datetime import date

import pytest

from stays.clean import count_nights


def test_booking_44_is_five_nights():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) == 5


def test_same_day_is_refused():
    with pytest.raises(ValueError):
        count_nights(date(2020, 1, 12), date(2020, 1, 12))
