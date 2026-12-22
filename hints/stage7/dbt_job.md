## Hint 1

Two `run` steps and one `uses` step. Only the dbt step needs a working directory.

## Hint 2

The path of the artifact starts at the top of the repo, not in the working directory of another step. To run a step after a failure, use `if: always()`.

## Hint 3

```yaml
      - run: uv run sqlfluff lint warehouse/models
      - working-directory: warehouse
        env:
          DBT_SCHEMA: pr_${{ github.event.number }}
        run: uv run dbt build --target ci
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: run-results
          path: warehouse/target/run_results.json
```
