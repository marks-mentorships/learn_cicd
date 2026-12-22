## Hint 1

Copy the `prod` block, change its name, and look at how its `path` reads an environment variable.

## Hint 2

`env_var` takes the name of the variable and a default value. Because the line starts with `{{`, YAML needs double quotes around it.

## Hint 3

```yaml
    ci:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'ci') }}"
      threads: 4
```
