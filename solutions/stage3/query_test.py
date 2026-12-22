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
    con.execute(
        """
        insert into bookings values
            ('Hanoi', 100, 'paid'),
            ('Hanoi', 50, 'paid'),
            ('Hanoi', 70, 'pending'),
            ('Sa Pa', 30, 'paid')
        """
    )
    assert con.execute(PAID_REVENUE).fetchall() == [("Hanoi", 150), ("Sa Pa", 30)]
