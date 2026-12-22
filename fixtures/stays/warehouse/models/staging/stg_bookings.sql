select
    id as booking_id,
    user_id,
    listing_id,
    check_in,
    check_out,
    status,
    created_at,
    date_diff('day', check_in, check_out) as nights
from {{ ref('raw_bookings') }}
