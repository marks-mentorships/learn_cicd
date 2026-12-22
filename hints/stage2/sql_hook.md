## Hint 1

pre-commit gives a hook the names of the files that match. Two keys decide which: `types` and `files`.

## Hint 2

`files` is a regular expression, matched against the path from the top of the repo. Start it with `^` and end it with `\.sql$`.

## Hint 3

```yaml
      - id: sqlfluff-lint
        name: sqlfluff lint
        entry: sqlfluff lint
        language: unsupported
        files: ^warehouse/models/.*\.sql$
```
