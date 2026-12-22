## Hint 1

Two new keys: `markers` is a list of names with descriptions, and `addopts` holds options that pytest adds to every run.

## Hint 2

The option that selects by marker is `-m`. On the command line it would be `pytest -m "not slow"`. The option for unknown markers is `--strict-markers`.

## Hint 3

```toml
markers = ["slow: reads every booking"]
addopts = ["--strict-markers", "-m", "not slow"]
```

A later `-m slow` on the command line wins over the one in `addopts`.
