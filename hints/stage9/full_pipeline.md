## Hint 1

Build it job by job, and run actionlint after each one. Your files from split_jobs, python_matrix and dbt_job have most of the lines.

## Hint 2

`ci-ok` needs `if: always()`. Without it, the job is skipped when another job fails, and a skipped job counts as success. The result of a job is `needs.<job>.result`: success, failure, cancelled or skipped.

## Hint 3

The gate job:

```yaml
  ci-ok:
    needs: [lint, test, warehouse]
    if: always()
    runs-on: ubuntu-latest
    steps:
      - run: |
          test "${{ needs.lint.result }}" = success
          test "${{ needs.test.result }}" = success
          test "${{ needs.warehouse.result }}" = success
```

The other three are the jobs from Stage 5, with the sqlfluff step added to `lint` and `--target ci` added to dbt.
