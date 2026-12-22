## Hint 1

`echo $?` prints the exit code of the command before it. Run it straight away: any other command in between replaces the value.

## Hint 2

0 means the check passed. Anything else means it failed. Two of the four checks fail here: one about Python, one about the data.

## Hint 3

`ruff check .` finds an unused import and ends with 1. `dbt build` finds a city that is not on the list and ends with 1. The other two end with 0. So `blocks_merge: [ruff, dbt]`.
