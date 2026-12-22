## Hint 1

The value travels in two hops: from the step to the job, then from the job to the next job.

## Hint 2

Step to job: `rows: ${{ steps.<step id>.outputs.rows }}` under the job's `outputs:`. Job to job: `${{ needs.count.outputs.rows }}`.

## Hint 3

```yaml
    outputs:
      rows: ${{ steps.count.outputs.rows }}
    steps:
      - uses: actions/checkout@v7
      - id: count
        run: |
          rows=$(tail -n +2 warehouse/seeds/raw_bookings.csv | wc -l | tr -d ' ')
          echo "rows=$rows" >> "$GITHUB_OUTPUT"
```

In `publish`: `needs: count`, then a step with `env: ROWS: ${{ needs.count.outputs.rows }}` and `run: echo "$ROWS bookings"`.
