# The practice repo and your tools

## The company

**stays** is a small homestay booking app in Hanoi. Guests book listings. Every booking is one row.

The people are Linh (founder), Tuan (engineer), An (analyst), Hoa (marketing) and Bao (sales).

The data is small: 60 users, 24 listings and 400 bookings, in four cities.

## The tree

```
stays/          Python functions that clean raw values
tests/          pytest tests for those functions
scripts/        small Python scripts that later stages run
warehouse/      a dbt project that runs on DuckDB
pyproject.toml  the project and its tools
README.md
```

There are a few more files at the top, some with names that start with a dot. `ls -a` shows them.

GitHub reads workflows from `.github/workflows/`. The repo has no such folder yet. It appears when an exercise puts a workflow there.

**dbt** builds tables from SQL files. **DuckDB** is a database in one file. Inside `warehouse/`:

- `seeds/` holds the raw CSV files. `dbt` loads them as tables.
- `models/staging/` cleans them.
- `models/marts/` builds the tables that people read, such as `city_revenue`.
- The `.yml` files next to the models hold the data tests.
- `dbt build` loads the seeds, builds the models and runs the tests.

## How an exercise works

Each exercise is **one file** in `exercises/`. `cicd-lab` builds a copy of the practice repo with your file in its place.

Run it from the course folder:

```bash
uv run cicd-lab ready_check
```

```
Built playground/ready_check/ with your file at answers.yml
Next: cd playground/ready_check
```

- `ready_check` is the id of the exercise.
- The copy is in `playground/ready_check/`, with its own git history.
- `cicd-lab` deletes and rebuilds that folder every time. Edit the file in `exercises/`, not the copy.

The loop is: edit the file, build the repo, look around, press `v`.

![The file first_workflow.yml in exercises is copied by cicd-lab into the practice repo in playground, as .github/workflows/ci.yml.](../../images/stage0/stays_tour/lab_copy.png)

## Exit codes

Every command ends with a number, its **exit code**. `0` means it passed. Any other number means it failed. CI decides green or red from this number, not from the words on the screen.

`echo $?` prints the exit code of the last command. Run it right away: the next command replaces the number.

### Try it

Turn on the course's tools, build a clean copy and go into it:

```bash
cd ~/learn_cicd
source .venv/bin/activate
uv run cicd-lab ready_check
cd playground/ready_check
```

**ruff** checks Python code. On the clean repo:

```
$ ruff check .
All checks passed!
$ echo $?
0
```

Now add a file with an import that nothing uses:

```
$ echo 'import os' > stays/extra.py
$ ruff check .
F401 [*] `os` imported but unused
 --> stays/extra.py:1:8
  |
1 | import os
  |        ^^
help: Remove unused import: `os`
  |
  - import os
  |

Found 1 error.
[*] 1 fixable with `--fix`.
$ echo $?
1
```

- `F401` is the name of the rule.
- `stays/extra.py:1:8` is the file, line 1, column 8.
- `rm stays/extra.py` removes the file again.

In the lab you type `ruff check .`, because you turned on the course's tools. In a workflow you write `uv run ruff check .`, because a new machine has nothing turned on.

To run dbt, step into `warehouse/`. The brackets bring you back afterwards:

```bash
(cd warehouse && dbt build)
echo $?
```

## Tools and versions

The course installs fixed versions, so your output matches the lessons.

| Tool | Version | What it does |
|---|---|---|
| ruff | 0.17.8 | lints and formats Python |
| sqlfluff | 4.6.1 | lints SQL |
| pytest | 9.2.0 | runs Python tests |
| pre-commit | 4.7.0 | runs checks before a commit |
| dbt | 1.12.8 | builds and tests tables |
| actionlint | 1.7.12 | checks workflow files |

Most tools answer `--version` with a line or a few. In `dbt`, look for the right line:

```
$ dbt --version
Core:
  - installed: 1.12.8
  - latest:    1.12.8 - Up to date!

Plugins:
  - duckdb: 1.12.0 - Up to date!
...
```

Your number is the one next to `installed`. dbt may also print a notice that dbt v2 is available. The course stays on 1.12.8. Do not upgrade.

## Docker and act

**act** runs a GitHub workflow on your computer, inside Docker. Only the three exercises of Stage 6 need the two. You can set them up later. The README says how.

## Common mistakes

- **`command not found: ruff`.** The course's tools are off. Run `source .venv/bin/activate` from the course folder.
- **Editing inside `playground/`.** The next `cicd-lab` deletes your edit.
- **Running `cicd-lab` from inside `playground/`.** `uv` then installs the copy's own project first. After that it says `Failed to spawn: cicd-lab`, or it rebuilds the folder you are standing in. Go back to the course folder first: `cd ~/learn_cicd`.
- **Reading `echo $?` too late.** It shows the last command only. A second `echo $?` shows the result of the first `echo`.

Press `n` and do the exercise.
