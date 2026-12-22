## Hint 1

With one row, the sum and the largest amount are the same number. How many paid rows does one city need?

## Hint 2

Give Hanoi two paid rows and one pending row. `fetchall()` returns a list of tuples, ordered by city.

## Hint 3

Insert `('Hanoi', 100, 'paid'), ('Hanoi', 50, 'paid'), ('Hanoi', 70, 'pending')` and write:

```python
assert con.execute(PAID_REVENUE).fetchall() == [("Hanoi", 150)]
```
