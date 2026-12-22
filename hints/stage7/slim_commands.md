## Hint 1

The manifest is in `target/`. The next dbt command overwrites it, so copy it first.

## Hint 2

The selector is `state:modified+`. It needs `--state` with the folder that holds the old manifest. `--defer` makes `ref('fct_bookings')` point to production.

## Hint 3

```bash
mkdir -p ../prod-state
cp target/manifest.json ../prod-state/
```

```bash
dbt build --target ci --select state:modified+ --defer --state ../prod-state
```
