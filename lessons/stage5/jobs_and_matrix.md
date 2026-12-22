# Many jobs, many versions

In Stage 4 your workflow had one job. This page splits it, orders the parts, and runs one job for several Python versions.

## Why split a job

Steps in one job run one after another. When a step fails, the steps after it do not run. A lint error therefore hides whether the tests pass.

With several jobs:

- Jobs that do not depend on each other start at the same time.
- Every job becomes its own check. A red check called `test` says what broke before you open a log.

## `needs`: wait for these jobs

A **job** waits for other jobs when you name them in `needs`. It takes one name or a list.

```yaml
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      # checkout, setup-uv, uv sync, then the two ruff commands
  test:
    runs-on: ubuntu-latest
    steps:
      # checkout, setup-uv, uv sync, then pytest
  warehouse:
    needs: [lint, test]
    runs-on: ubuntu-latest
    steps:
      # checkout, setup-uv, uv sync, then dbt build
```

This is only the shape. The `#` lines stand for steps you write in the exercise.

![Three lanes start together: lint, test on Python 3.12 and test on Python 3.13. A fourth box, warehouse, starts only when all three are green.](../../images/stage5/jobs_and_matrix/lanes.png)

`lint` and `test` have no `needs`, so they start together. `warehouse` starts when both are green. If one of them fails, `warehouse` is **skipped**.

## Every job starts on an empty machine

Jobs do not share files. What `lint` installed is gone for `test`. So each job repeats the setup:

```yaml
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
```

## Worked example: one job cut into three

These results come from the offline runner of this course, which runs the workflow on your computer. It was not GitHub.

On a copy of the repo with an unused import (the variant `bad_python`), the three-job workflow ends like this:

| Job | Result |
|---|---|
| `lint` | failure |
| `test` | success |
| `warehouse` | skipped |

The log of `lint` names the problem:

```
F401 [*] `os` imported but unused
 --> stays/extra.py:1:8
```

With one job, `ruff check` would fail first, and `pytest` and `dbt build` would never start.

## Is it faster?

The commands of the one-job workflow, each timed 5 times on the author's Mac while it was busy. The table shows the middle value. This was not GitHub, and your numbers will differ.

| Command | Time |
|---|---|
| `uv sync --locked` (packages already downloaded) | 0.1 s |
| `ruff check .` | 0.1 s |
| `ruff format --check .` | 0.1 s |
| `pytest -q` | 0.2 s |
| `dbt build` | 3.3 s |

`dbt build` is most of the time, and it still has to wait. So for this small repo, three jobs save little or nothing. Each job also needs its own machine and repeats the setup, so the total machine time goes **up**. You split here to get clear check names and to see every result. Splitting saves time when the independent jobs are slow.

## One job, several versions: `strategy.matrix`

A **matrix** is a list of values. The job runs once for each value.

```yaml
  test:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          python-version: ${{ matrix.python-version }}
      - run: uv sync --locked
      - run: uv run pytest
```

- `strategy.matrix.python-version` is the list. You choose the key name.
- `${{ matrix.python-version }}` is the value for this run.
- `with.python-version` tells setup-uv which Python to use.
- The checks are named `test (3.12)` and `test (3.13)`.

On your computer you can pick a version with the `UV_PYTHON` variable, which setup-uv sets on GitHub. In a lab folder, this command:

```bash
UV_PYTHON=3.12 uv run pytest
```

prints (lines shortened):

```
platform darwin -- Python 3.12.14, pytest-9.2.0, pluggy-1.7.0
============================== 2 passed in 0.01s ===============================
```

uv may download that Python first. It also rebuilds `.venv` for that version.

The offline runner repeats the job once per value, but it does **not** switch Python. Only GitHub shows you the three versions for real.

## Quote the versions

YAML reads a bare `3.10` as a number, and the number 3.10 is 3.1. Python's YAML reader shows it:

```bash
python -c 'import yaml; print(yaml.safe_load("python-version: [3.9, 3.10, 3.11]"))'
```

```
{'python-version': [3.9, 3.1, 3.11]}
```

Write `"3.10"`, with quotes.

## `fail-fast: false`

By default, when one run of a matrix fails, GitHub cancels the others. Then you do not know whether the bug is in one version or in all of them.

```yaml
    strategy:
      fail-fast: false
```

Now the other versions finish. (GitHub's workflow syntax reference, checked December 2026.)

## Common mistakes

- Forgetting the setup steps in the second job. It starts with no code and no packages.
- Putting `needs` on every job. Then they run one after another again.
- A name in `needs` that is not a job. `actionlint` catches it:

```
.github/workflows/ci.yml:8:3: job "warehouse" needs job "test" which does not exist in this workflow [job-needs]
```

- Versions without quotes.

Press `n` and do the exercise.
