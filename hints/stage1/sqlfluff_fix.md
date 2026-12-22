## Hint 1

From the course folder, run `sqlfluff fix --config fixtures/stays/.sqlfluff exercises/stage1/sqlfluff_fix.sql`. It fixes everything except two problems.

## Hint 2

The rule RF02 says a column needs its table name when the query has more than one table. Which table do `amount` and `status` come from?

## Hint 3

Write `sum(b.amount)` and `b.status`, add `as` before every alias, and use lower case for keywords. `sqlfluff fix` handles the line breaks.
