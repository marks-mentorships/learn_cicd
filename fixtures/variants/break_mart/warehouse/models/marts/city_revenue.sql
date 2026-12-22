select
    city,
    count(*) as paid_bookings,
    sum(nights) as paid_nights,
    sum(amount) as revenue
from {{ ref('fct_bookings') }}
where status = 'paid'
group by city, nights
