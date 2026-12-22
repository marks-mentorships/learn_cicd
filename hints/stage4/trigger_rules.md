## Hint 1

Four things go under `on:`: `pull_request` with two filters, `schedule`, and `workflow_dispatch` with nothing after the colon.

## Hint 2

`paths` is a list. A pattern that starts with `!` takes files out again, and it must come after the pattern that let them in. Put quotes around it: `!` means something else to YAML. For the time, subtract 7 hours.

## Hint 3

```yaml
on:
  pull_request:
    branches: [main]
    paths:
      - "warehouse/**"
      - "!warehouse/**/*.md"
  schedule:
    - cron: "0 2 * * *"
  workflow_dispatch:
```
