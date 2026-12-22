## Hint 1

Run the commands one at a time from the course folder. Each prints a version number, sometimes with other words around it.

## Hint 2

`ruff --version` prints `ruff 0.17.8`. The line in the file becomes `ruff: "0.17.8"`. Keep the quotes: without them YAML may read a version such as 2.50 as the number 2.5.

## Hint 3

With the course's pinned versions the file is:

```yaml
ruff: "0.17.8"
sqlfluff: "4.6.1"
pytest: "9.2.0"
pre-commit: "4.7.0"
dbt: "1.12.8"
actionlint: "1.7.12"
```
