## Hint 1

The step has a `with:` block with `path`, `key` and `restore-keys`.

## Hint 2

The operating system is `${{ runner.os }}`. The hash of a file is `${{ hashFiles('name') }}`, with single quotes. A restore key is the beginning of the real key.

## Hint 3

```yaml
      - uses: actions/cache@v6
        with:
          path: ~/.cache/pre-commit
          key: pre-commit-${{ runner.os }}-${{ hashFiles('.pre-commit-config.yaml') }}
          restore-keys: pre-commit-${{ runner.os }}-
```
