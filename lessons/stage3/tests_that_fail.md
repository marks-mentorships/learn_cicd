# Tests that can fail

A linter reads your code. It does not run it, so it cannot know that 12 January to 17 January is 5 nights. A **test** runs the code and compares the result with an answer you already know.

A test that passes proves little by itself. It is useful only if it **fails when the code is wrong**.

The examples run in a lab copy of the practice repo. From the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab write_tests
cd playground/write_tests
```

`cicd-lab` rebuilds this folder each time you run it. Use it for experiments only.

## Anatomy of a test

The function under test is in `stays/clean.py`:

```python
def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
```

A test has three parts: **prepare** the input, **call** the code, **compare** the result.

```python
def test_booking_44():
    check_in, check_out = date(2020, 1, 12), date(2020, 1, 17)  # prepare
    nights = count_nights(check_in, check_out)                  # call
    assert nights == 5                                          # compare
```

- pytest runs functions whose names start with `test_`, in files whose names start with `test_`.
- `assert` passes when the expression after it is true. When it is false, the test fails.

## Weak tests

Here are two tests for booking 44. Put them in a new file, `tests/test_demo.py`:

```python
from datetime import date

from stays.clean import count_nights


def test_weak():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) > 0


def test_sharp():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) == 5
```

```bash
pytest -q tests/test_demo.py
```

```
..                                                                       [100%]
2 passed in 0.01s
```

Each dot is one passed test. `-q` means quiet: less text.

Both are green, so you cannot tell them apart yet. Now break the code on purpose. In `stays/clean.py`, add `+ 1` to the line that counts the nights:

```python
    nights = (check_out - check_in).days + 1
```

Run the same command:

```
.F                                                                       [100%]
=================================== FAILURES ===================================
__________________________________ test_sharp __________________________________

    def test_sharp():
>       assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) == 5
E       assert 6 == 5
E        +  where 6 = count_nights(datetime.date(2020, 1, 12), datetime.date(2020, 1, 17))
E        +    where datetime.date(2020, 1, 12) = date(2020, 1, 12)
E        +    and   datetime.date(2020, 1, 17) = date(2020, 1, 17)

tests/test_demo.py:11: AssertionError
=========================== short test summary info ============================
FAILED tests/test_demo.py::test_sharp - assert 6 == 5
1 failed, 1 passed in 0.03s
```

`test_weak` still passes: 6 is more than 0. So are 100 and every other wrong answer above 0. `assert result` is just as weak, because every number except 0 counts as true.

Read a failure from the lines that start with `E`. Here: the code said 6, the test expected 5.

Put the code back before you go on:

```bash
git restore stays/clean.py
```

`git restore` throws away your edits to that file and brings back the committed version.

![One function, count_nights, has two bugs. The weak test is a net with big holes and both bugs fall through. The sharp tests are a fine net and catch both.](../../images/stage3/tests_that_fail/two_nets.png)

The picture shows a second bug: the function accepts a check-out on the same day. `== 5` does not catch that one. You need a test that calls the function with that input, which is what `pytest.raises` is for.

## Edge cases in data code

An **edge case** is an input at the border of what the code expects. Data is full of them.

| Edge case | Example call | What this code does |
|---|---|---|
| empty | `parse_price("")` | `ValueError` |
| missing | `parse_price(None)` | `AttributeError` |
| same day | `count_nights(date(2020, 1, 12), date(2020, 1, 12))` | `ValueError` |
| wrong order | `count_nights(date(2020, 1, 17), date(2020, 1, 12))` | `ValueError` |
| odd spelling | `clean_city("HANIO")` | `'Hanoi'` |
| odd spelling | `parse_price("1,200")` | `1.2` |

The last row is a surprise. The function reads the comma as a decimal point, so one thousand two hundred becomes 1.2. Trying edge cases is how you find such things.

## `pytest.raises`: the code must refuse bad input

Some inputs must end in an error. A negative price is one. `pytest.raises` passes only if the code inside its block raises that error.

```python
import pytest

from stays.clean import parse_price


def test_negative_price_is_refused():
    with pytest.raises(ValueError):
        parse_price("-3")
```

If the code accepts `-3`, the test fails:

```
E       Failed: DID NOT RAISE ValueError
```

## `parametrize`: one test, a table of cases

Do not copy a test four times to try four inputs. Write the inputs and expected outputs as a table. Put both tests in `tests/test_price.py`:

```python
import pytest

from stays.clean import parse_price


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("12.5", 12.5),
        ("12,5", 12.5),
        (" 40 ", 40.0),
        ("0", 0.0),
    ],
)
def test_parse_price(raw, expected):
    assert parse_price(raw) == expected


def test_negative_price_is_refused():
    with pytest.raises(ValueError):
        parse_price("-3")
```

- `@pytest.mark.parametrize` sits right above the function.
- The first value names the arguments. The function takes the same names.
- Each pair in the list is one case. pytest runs the function once per case.

```bash
pytest -v tests/test_price.py
```

`-v` means verbose: one line per test. The header lines are cut here.

```
tests/test_price.py::test_parse_price[12.5-12.5] PASSED                  [ 20%]
tests/test_price.py::test_parse_price[12,5-12.5] PASSED                  [ 40%]
tests/test_price.py::test_parse_price[ 40 -40.0] PASSED                  [ 60%]
tests/test_price.py::test_parse_price[0-0.0] PASSED                      [ 80%]
tests/test_price.py::test_negative_price_is_refused PASSED               [100%]

============================== 5 passed in 0.16s ===============================
```

The part in `[ ]` shows the case. When one fails, you know which input did it.

## Break it, run it, put it back

This is how you test a test:

1. Break the code on purpose.
2. Run the test. It must fail.
3. Put the code back. The test must pass again.

For example, change `if price < 0:` to `if price < -100:` in `parse_price` and run `pytest -q tests/test_price.py`:

```
FAILED tests/test_price.py::test_negative_price_is_refused - Failed: DID NOT ...
1 failed, 4 passed in 0.04s
```

Then undo the change:

```bash
git restore stays/clean.py
```

The two exercises after this page do step 2 for you. The check runs your tests on the correct code, then on broken copies.

## Common mistakes

- `assert result` or `assert result > 0`. Compare with the exact value.
- Testing only the normal input. The bugs sit at the edges.
- Putting two calls in one `pytest.raises` block. The block stops at the first error, so the second call never runs.
- Leaving the code broken after step 2.

Press `n` and do the exercise.
