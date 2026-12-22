"""SQL that the weekly revenue mail uses."""

PAID_REVENUE = """
select city, sum(amount) as revenue
from bookings
where status = 'paid'
group by city
order by city
"""
