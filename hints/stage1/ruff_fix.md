## Hint 1

From the course folder, run `ruff check --fix --config fixtures/stays/pyproject.toml exercises/stage1/ruff_fix.py`. It fixes six problems and lists the three that need you.

## Hint 2

Compare with None using `is not None`. Delete the variable nobody uses. For the bare `except:`, ask what it is really checking: is the list missing?

## Hint 3

Replace the try block with:

```python
if bookings is None:
    bookings = []
bookings.append(booking_id)
return bookings
```

In `average_price`, remove `today` and write `if p is not None`. Run the `ruff check --fix` command from hint 1 again to drop the unused imports, then the same command with `ruff format` in place of `ruff check --fix`.
