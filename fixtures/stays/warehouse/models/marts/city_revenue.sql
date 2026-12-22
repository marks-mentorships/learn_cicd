select
    city,
    count(*) as paid_bookings,
    sum(amount) as revenue
from {{ ref('fct_bookings') }}
where status = 'paid'
group by city
