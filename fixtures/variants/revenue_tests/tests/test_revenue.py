from stays.revenue import add_booking, average_price


def test_average_price_skips_missing():
    assert average_price([10.0, None, 20.0]) == 15.0


def test_average_price_of_nothing_is_zero():
    assert average_price([None]) == 0.0


def test_each_call_starts_a_new_list():
    add_booking(1)
    assert add_booking(2) == [2]


def test_the_callers_own_list_grows():
    bookings = []
    add_booking(1, bookings)
    assert bookings == [1]
