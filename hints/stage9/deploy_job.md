## Hint 1

Four keys go on the job, next to `runs-on`: `needs`, `if`, `environment` and `concurrency`.

## Hint 2

The full name of the branch is in `github.ref`: `refs/heads/main`. `concurrency` takes a `group` and `cancel-in-progress`.

## Hint 3

```yaml
    needs: check
    if: github.ref == 'refs/heads/main'
    environment: production
    concurrency:
      group: deploy-production
      cancel-in-progress: false
```

```yaml
      - uses: actions/upload-artifact@v7
        with:
          name: prod-state
          path: prod-state/
          if-no-files-found: error
```
