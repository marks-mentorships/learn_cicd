## Hint 1

dbt has four built-in tests: unique, not_null, accepted_values and relationships. You need three of them.

## Hint 2

Tests go in a list called `data_tests` under the column. `relationships` needs two arguments: `to` (a ref) and `field`.

## Hint 3

```yaml
      - name: listing_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_listings')
                field: listing_id
```

and under `booking_id`: `data_tests: [unique, not_null]`
