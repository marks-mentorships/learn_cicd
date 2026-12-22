## Hint 1

`> 0` accepts 5, 6 and 100. What is the one right answer?

## Hint 2

To check that a call raises an error, put the call inside `with pytest.raises(ValueError):`. Import pytest at the top.

## Hint 3

```python
def test_booking_44_is_five_nights():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) == 5


def test_same_day_is_refused():
    with pytest.raises(ValueError):
        count_nights(date(2020, 1, 12), date(2020, 1, 12))
```
