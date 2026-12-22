select
    bookings.booking_id,
    bookings.user_id,
    bookings.listing_id,
    listings.city,
    bookings.status,
    bookings.created_at,
    bookings.nights,
    bookings.nights * listings.price_per_night as amount
from {{ ref('stg_bookings') }} as bookings
inner join {{ ref('stg_listings') }} as listings
    on bookings.listing_id = listings.listing_id
