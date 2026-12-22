## Hint 1

The first messages are about names: an event, a key of the job, and a job that does not exist. Compare each with the lesson.

## Hint 2

`github` has no property `branch`. In a pull request, the name of the branch is `github.head_ref`. A step can have only one `run`: put two commands in one block with `|`.

## Hint 3

Fix these five: `pull_request:`, `runs-on:`, `needs: lint`, `${{ github.head_ref }}`, and

```yaml
        run: |
          echo "testing $BRANCH"
          uv run pytest
```
