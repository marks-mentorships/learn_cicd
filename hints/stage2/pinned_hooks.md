## Hint 1

A branch such as `main` moves, so two people can get different hooks. A tag stays the same.

## Hint 2

sqlfluff's tags are `4.6.0`, `4.6.1` and so on, with no `v`. Options for a hook go in a list called `args`.

## Hint 3

```yaml
      - id: detect-private-key
      - id: check-added-large-files
        args: [--maxkb=500]
```

The three `rev` values are `v6.0.0`, `v0.17.8` and `4.6.1`. The ruff hooks are `ruff-check`, then `ruff-format`.
