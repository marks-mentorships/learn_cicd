## Hint 1

Start by copying the job twice. Each copy keeps the first three steps (checkout, setup-uv, uv sync) and only its own checks.

## Hint 2

A job waits for others with `needs`. It takes one name or a list.

## Hint 3

Under `warehouse:` write `needs: [lint, test]`. Do not put `needs` on `lint` or `test`. The warehouse job ends with:

```yaml
      - run: uv run dbt build
        working-directory: warehouse
```
