## Hint 1

There are two levels: `[tool.ruff]` for line length and Python version, `[tool.ruff.lint]` for the rules.

## Hint 2

The rule families go in a list called `select`. The exception for one folder goes in a table called `[tool.ruff.lint.per-file-ignores]`, where the key is a file pattern in quotes.

## Hint 3

```toml
[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["E501"]
```
