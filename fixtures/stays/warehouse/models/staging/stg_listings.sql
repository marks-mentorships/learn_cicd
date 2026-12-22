select
    id as listing_id,
    name as listing_name,
    cast(replace(price_per_night, ',', '.') as decimal(10, 2)) as price_per_night,
    case when city = 'Hanio' then 'Hanoi' else city end as city
from {{ ref('raw_listings') }}
