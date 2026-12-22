## Hint 1

Three blocks change: the `env:` at the top goes away, `permissions:` takes its place, and the last step gains two keys.

## Hint 2

A step can have its own `env:` and its own `if:`. The name of the event is `github.event_name`.

## Hint 3

```yaml
permissions:
  contents: read
```

```yaml
      - name: Check the API token
        if: github.event_name == 'push'
        env:
          BOOKING_API_TOKEN: ${{ secrets.BOOKING_API_TOKEN }}
        run: uv run python scripts/check_api.py
```
