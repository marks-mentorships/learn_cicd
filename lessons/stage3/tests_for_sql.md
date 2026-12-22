# Test SQL, and choose which tests run

SQL can run without any error and still give a wrong number. Linh, Hoa and Bao ask for revenue. One of them counts pending bookings and one does not. Is it 150 or 220?

A test writes the answer down, so the argument happens once.

## A tiny table with a known answer

Do not test on the 400 real bookings. Make a table so small that you can add it up in your head:

| amount | status |
|---|---|
| 100 | paid |
| 50 | paid |
| 70 | pending |

Only paid bookings count, so the answer is 150. You decided that before running any code.

![A table with three bookings, paid 100, paid 50 and pending 70, goes into the query, and one number comes out, 150. A crossed out 220 is the answer of a query that also counts pending rows.](../../images/stage3/tests_for_sql/revenue_150.png)

## A fresh database for each test

**DuckDB** is a database that runs inside Python. `duckdb.connect()` with no file name makes one in memory. It is gone when the connection closes.

A pytest **fixture** is a function that prepares something a test needs. A test gets it by naming it as an argument.

Build the lab, from the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab query_test
cd playground/query_test
```

Save this as `tests/test_total.py`:

```python
import duckdb
import pytest

TOTAL_PAID = """
select sum(amount) as revenue
from bookings
where status = 'paid'
"""


@pytest.fixture
def con():
    con = duckdb.connect()  # in memory, gone after the test
    con.execute("create table bookings (amount integer, status text)")
    yield con
    con.close()


def test_total_paid(con):
    con.execute(
        """
        insert into bookings values
            (100, 'paid'),
            (50, 'paid'),
            (70, 'pending')
        """
    )
    assert con.execute(TOTAL_PAID).fetchall() == [(150,)]


def test_each_test_gets_an_empty_table(con):
    assert con.execute("select count(*) from bookings").fetchall() == [(0,)]
    assert con.execute(TOTAL_PAID).fetchall() == [(None,)]
```

- The code before `yield` runs before the test. The test receives `con`.
- The code after `yield` runs after the test and closes the database.
- Each test gets its own new table. Rows from one test never reach another.
- `fetchall()` returns a list of rows. Each row is a tuple, so one number looks like `(150,)`.

```bash
pytest -v tests/test_total.py
```

The header lines are cut here:

```
tests/test_total.py::test_total_paid PASSED                              [ 50%]
tests/test_total.py::test_each_test_gets_an_empty_table PASSED           [100%]

============================== 2 passed in 0.18s ===============================
```

## Include the row that must not count

The pending row is the important one. Without it, a query that counts everything also returns 150.

Break the query. Change `where status = 'paid'` to `where status in ('paid', 'pending')` and run `pytest -q tests/test_total.py`:

```
>       assert con.execute(TOTAL_PAID).fetchall() == [(150,)]
E       assert [(220,)] == [(150,)]
```

```
FAILED tests/test_total.py::test_total_paid - assert [(220,)] == [(150,)]
1 failed, 1 passed in 0.11s
```

Choose rows so that each likely mistake gives a different number.

## Markers: name a group of tests

Some tests are slow, for example one that reads every booking. You do not want to wait for it after each small edit.

A **marker** is a label on a test. You put it above the function:

```python
import pytest


@pytest.mark.slow
def test_reads_every_booking():
    with open("warehouse/seeds/raw_bookings.csv") as f:
        assert len(f.readlines()) == 401
```

`-m` selects tests by marker:

| Command | What runs |
|---|---|
| `pytest -m slow` | only tests marked `slow` |
| `pytest -m "not slow"` | all the others |

A lab with that file in `tests/test_slow.py`:

```bash
cd ../..
uv run cicd-lab test_markers --variant slow_tests
cd playground/test_markers
pytest -q -m slow
```

The new marker is not registered yet, so pytest warns. The path is shortened here:

```
  .../tests/test_slow.py:4: PytestUnknownMarkWarning: Unknown pytest.mark.slow - is this a typo?  You can register custom marks to avoid this warning - for details, see https://docs.pytest.org/en/stable/how-to/mark.html
```

```
1 passed, 2 deselected, 1 warning in 0.02s
```

**Deselected** means pytest found the test and left it out.

## `addopts` and `--strict-markers`

The settings for pytest are in `pyproject.toml`, under `[tool.pytest.ini_options]`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
markers = ["slow: reads every booking, runs on main only"]
addopts = ["--strict-markers", "-m", "not slow"]
```

- `markers` registers each marker name, with a short description after the colon.
- `addopts` holds options that pytest adds to every run. Each option and each value is its own item. `not slow` is one value, so it stays together.
- `--strict-markers` turns an unregistered marker into an error.

Add the last two lines to the lab's `pyproject.toml`. Now a plain run skips the slow test:

```
$ pytest -q
..                                                                       [100%]
2 passed, 1 deselected in 0.01s
```

An `-m` that you type wins over the one in `addopts`:

```
$ pytest -q -m slow
.                                                                        [100%]
1 passed, 2 deselected in 0.01s
```

Why be strict? Suppose someone types `@pytest.mark.slwo`. Without `--strict-markers`, pytest only warns. The test runs in the quick run, and `-m slow` never picks it. A warning is easy to miss, because the run stays green. With `--strict-markers`:

```
==================================== ERRORS ====================================
_____________________ ERROR collecting tests/test_typo.py ______________________
'slwo' not found in `markers` configuration option
=========================== short test summary info ============================
ERROR tests/test_typo.py - Failed: 'slwo' not found in `markers` configuratio...
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 deselected, 1 error in 0.08s
```

**Collecting** is the first step, where pytest reads the files and lists the tests. An error there stops the whole run.

## Exit codes

A check in CI reads only the **exit code**. 0 is green, anything else is red.

| Exit code | Meaning |
|---|---|
| 0 | all tests that ran passed |
| 1 | at least one test failed |
| 2 | the run was interrupted, for example by the collection error above |
| 4 | wrong usage, for example a file that does not exist, or with `--strict-markers` an unknown name after `-m` |
| 5 | no tests ran |

Exit code 5 protects you. If a typo in your selection leaves nothing to run, the check is red, not green. `-k` selects tests by name:

```
$ pytest -q -k nothing

3 deselected in 0.01s
$ echo $?
5
```

`echo $?` prints the exit code of the command before it.

## Common mistakes

- No row that should be left out. The test then cannot catch a wrong filter.
- Only one row per group. A sum and a largest value are then the same number.
- Splitting `not slow` into `"not", "slow"` in `addopts`. pytest then reads `slow` as a file name and stops with `ERROR: file or directory not found: slow`.
- Using a marker without registering it.

Press `n` and do the exercise.
