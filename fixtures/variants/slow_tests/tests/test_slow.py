import pytest


@pytest.mark.slow
def test_reads_every_booking():
    with open("warehouse/seeds/raw_bookings.csv") as f:
        assert len(f.readlines()) == 401
