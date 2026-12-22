## Hint 1

`push` can filter on `tags` just as it does on `branches`. With only `tags` there, pushes to branches do not start the workflow.

## Hint 2

`test "$a" = "$b"` ends with exit code 1 when the two texts differ, and that fails the step.

## Hint 3

```yaml
on:
  push:
    tags: ["v*"]

permissions:
  contents: write
```

In the version step: `test "$GITHUB_REF_NAME" = "v$(uv version --short)"`. After it: `- run: uv run pytest`
