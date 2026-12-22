-- Exercise: Clean a dbt model
--
-- Goal: make `sqlfluff lint` pass on this model.
--
-- The model returns the paid revenue per month. It must keep the same column
-- names and the same numbers. sqlfluff fix does most of the work. Read what it
-- leaves for you: it will not choose names or qualify columns on its own.
-- Do not add `noqa` comments.
--
-- Try it:
--     uv run cicd-lab sqlfluff_fix
--     cd playground/sqlfluff_fix && sqlfluff lint warehouse/models
-- Check it: press v in cicd-learn.

SELECT date_trunc('month', b.created_at) as revenue_month,
  COUNT(*) paid_bookings, SUM(amount) AS revenue
from {{ ref('fct_bookings') }} b
INNER JOIN {{ ref('stg_users') }} guests on b.user_id = guests.user_id
WHERE status='paid'
GROUP BY 1
