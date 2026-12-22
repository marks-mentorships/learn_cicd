select
    date_trunc('month', b.created_at) as revenue_month,
    count(*) as paid_bookings,
    sum(b.amount) as revenue
from {{ ref('fct_bookings') }} as b
inner join {{ ref('stg_users') }} as guests on b.user_id = guests.user_id
where b.status = 'paid'
group by 1
