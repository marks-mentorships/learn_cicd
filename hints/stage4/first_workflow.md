## Hint 1

The runner is empty. Without the checkout action there is no `uv.lock` to install from.

## Hint 2

Under `on:`, `push:` takes a `branches:` list. Each check is its own `- run:` step.

## Hint 3

```yaml
on:
  pull_request:
  push:
    branches: [main]
```

First step: `- uses: actions/checkout@v7`. Last three steps:

```yaml
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest
```
