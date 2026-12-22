select
    id as user_id,
    email,
    created_at
from {{ ref('raw_users') }}
