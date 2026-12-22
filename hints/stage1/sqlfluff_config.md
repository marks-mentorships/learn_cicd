## Hint 1

Three settings go under `[sqlfluff]`. The other two sections need one setting each.

## Hint 2

The names are `dialect`, `templater`, `max_line_length`, `apply_dbt_builtins` and `capitalisation_policy`.

## Hint 3

```ini
[sqlfluff]
dialect = duckdb
templater = jinja
max_line_length = 88

[sqlfluff:templater:jinja]
apply_dbt_builtins = True

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = lower
```
