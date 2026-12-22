## Hint 1

Two steps are missing: a `cp`, and the dbt command from the exercise before this one.

## Hint 2

The dbt step runs in `warehouse/`, so the state folder is one level up: `--state ../prod-state`.

## Hint 3

```yaml
permissions:
  contents: read
  actions: read
```

```yaml
      - run: cp prod-state/stays.duckdb warehouse/stays.duckdb
      - working-directory: warehouse
        run: uv run dbt build --target ci --select state:modified+ --defer --state ../prod-state
```
