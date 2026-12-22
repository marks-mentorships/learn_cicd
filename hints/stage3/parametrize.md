## Hint 1

`@pytest.mark.parametrize` goes right above the function. It takes the argument names and a list of cases.

## Hint 2

The function needs one parameter per name: `def test_clean_city(raw, expected):`. Each case is a pair such as `("Hanio", "Hanoi")`.

## Hint 3

```python
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Hanio", "Hanoi"),
        ("ha noi", "Hanoi"),
        ("  Hoi   An ", "Hoi An"),
        ("sa pa", "Sa Pa"),
        ("Da Nang", "Da Nang"),
    ],
)
def test_clean_city(raw, expected):
    assert clean_city(raw) == expected
```
