## Hint 1

The second hook has the same five keys as the first. Copy it and change what differs.

## Hint 2

The command that only reports is `ruff format --check`. Without `--check`, ruff rewrites the file.

## Hint 3

```yaml
      - id: ruff-format
        name: ruff format
        entry: ruff format --check --force-exclude
        language: unsupported
        types: [python]
```

Add `types: [python]` to the first hook too.
