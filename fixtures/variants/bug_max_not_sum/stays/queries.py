"""SQL that the weekly revenue mail uses."""

PAID_REVENUE = """
select city, max(amount) as revenue
from bookings
where status = 'paid'
group by city
order by city
"""
