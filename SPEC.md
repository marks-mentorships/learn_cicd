# learn_cicd: design

**Builders: the code blocks in this file are already unpacked into the repo. The files in the repo are now the source. Do not run the unpack script again: it would overwrite later work.**

The design record of the course "Learn CI/CD for data projects" (`cicd-learn`). Builders write the lessons, quizzes and drawings from it. `curriculum.yaml` holds the same items and the checks in machine form. When the two disagree, `curriculum.yaml` wins, and this file gets corrected.

**Who it is for.** Students and early-career people who aim at data analyst, analytics engineer or data engineer jobs. They know the terminal, git and GitHub, SQL, Python and Docker at beginner level. dbt is explained as far as this course needs it.

**What they can do at the end.** Write the CI workflow of a data repo from an almost empty file: lint, tests on several Python versions, `dbt build`, one gate check, and a deploy that cannot put a broken table in front of readers.

**Size.** 10 stages, 57 items: 20 lessons and 37 exercises.

| Stage | Lessons | Exercises |
| --- | --- | --- |
| 0 Setup and orientation | 2 | 2 |
| 1 Linting Python and SQL | 2 | 4 |
| 2 Pre-commit hooks | 2 | 4 |
| 3 Tests for data code | 2 | 4 |
| 4 Anatomy of a workflow | 3 | 4 |
| 5 Jobs, caches, secrets and artifacts | 2 | 5 |
| 6 Run workflows with act | 1 | 3 |
| 7 dbt in CI | 2 | 5 |
| 8 Branch rules and releases | 2 | 3 |
| 9 Deploy | 2 | 3 |

## What was tested, and how

Every scaffold, solution, fixture and verifier file in this document was run on 2026-12-22 on macOS (Apple M4 Pro, Docker 29):

- On Python 3.12, with the real engine (`learn_engine` at 69d6df5) and its smoke test: all 37 untouched scaffolds fail and all 37 solutions pass, the act exercises included. The whole walk took 5 to 7 minutes. The files were unpacked from this document first.
- The same 37 pairs ran again on Python 3.14 (what `uv sync` picked on that computer), with uv offline and the proxy variables pointing nowhere: same results. So no check needs the network once the packages are in uv's cache.
- Five workflow solutions, twelve cases with good and broken repos, gave the same job results in the offline runner and in act.
- Every "Try it" command in the scaffolds runs from the course root.
- On Python 3.13 only the install and `dbt --version` were tried.

Not tested: WSL, an amd64 runner image, anything on github.com. Rules about GitHub itself (skipped checks, forks, plans, permissions, default shells) were read in GitHub's documentation on the same day, not tried.

## How an exercise works

One exercise is one file that the learner edits. The verifier does the rest:

1. It copies the practice repo `fixtures/stays/` to a temporary folder outside the course repo.
2. It copies the item's `variants` over it, then the learner's file to its real place (`target`), for example `.github/workflows/ci.yml`.
3. It runs `git init` and commits everything, with a fixed name and date.
4. It runs the item's rules and deletes the folder.

`uv run cicd-lab <id>` builds the same repo in `playground/<id>/` for the learner, who can run every command by hand there. The folder is rebuilt each time, so edits belong in `exercises/`. `--variant NAME` adds a broken file, to watch a check turn red.

Why this shape: it needs only the fields that every course already uses (`exercise`, `original`), `reset` works without extra code, no exercise depends on the one before it, and no nested `.git` folder is committed.

Two consequences for authors:

- **The practice repo is not a second course environment.** Learners activate the course's own `.venv`, so in the lab they type `ruff check .`. In workflows they write `uv run ruff check .`, because that is right on a runner. Say this once, in `stays_tour`.
- **Never put a `.sqlfluff`, a `.pre-commit-config.yaml` or a `[tool.ruff]` table at the top of the course repo.** Tools look in parent folders, and `playground/` is inside the course repo.

## Pinned versions

Read from PyPI, Docker Hub and the tags of each repo on 2026-12-22, then installed and run.

| Tool | Version | Notes |
| --- | --- | --- |
| Python | 3.12 or newer | walked on 3.12 and 3.14 |
| ruff | 0.17.8 | |
| sqlfluff | 4.6.1 | jinja templater; `sqlfluff-templater-dbt` is not needed |
| pytest | 9.2.0 | |
| pre-commit | 4.7.0 | `language: system` is now called `unsupported`; the old name still works |
| dbt-core | 1.12.8 | dbt v2 is the default for new installs, so pin this exactly. dbt prints a notice about v2 with `dbt --version` |
| dbt-duckdb | 1.12.0 | |
| duckdb | 2.0.1 | |
| actionlint-py | 1.7.12.25 | actionlint 1.7.12. The package downloads the program from GitHub when it is installed |
| uv | 0.13.6 | in the runner image; learners may have another version |
| act | 0.2.99 | installed by the learner, Stage 6 only |
| runner image | `cicd-runner:1` | built from `docker/runner/Dockerfile`, `python:3.12-slim`, 1 GB on disk |

Actions used in workflows: `actions/checkout@v7`, `astral-sh/setup-uv@v10.4.2`, `actions/cache@v6`, `actions/upload-artifact@v7`, `actions/download-artifact@v8`. setup-uv has no moving major tag after `v7`: `@v10` does not exist. Hook repos: `pre-commit-hooks` `v6.0.0`, `ruff-pre-commit` `v0.17.8`, `sqlfluff` `4.6.1` (no `v`).

`ubuntu-latest` was Ubuntu 24.04 on that day.

## What the learner needs (`requires:`)

`curriculum.yaml` starts with the block that `cicd-learn doctor` reads: Python 3.12, uv, and the commands `git` and `bash`. No ports. Docker and act are left out of it on purpose: only the 3 exercises of Stage 6 need them, and `doctor` cannot mark something as optional. Their verifier says what is missing and mentions the skip key.

The internet is needed to install the course, to build the image, and the first time `uv sync` runs for the practice repo if uv's cache does not hold its packages. After that every check runs offline.

## The practice repo `stays`

A small homestay booking app in Hanoi, the same company as in the learn-data comics. `python fixtures/make_data.py` writes the CSV files. It uses only `random.Random(44).random()`, whose sequence is the same on Python 3.12 and 3.14 (checked by comparing the files).

| Seed file | Rows | Columns |
| --- | --- | --- |
| `raw_users.csv` | 60 | `id` integer, `email` text, `created_at` date |
| `raw_listings.csv` | 24 | `id` integer, `name` text, `city` text, `price_per_night` text |
| `raw_bookings.csv` | 400 | `id` integer, `user_id` integer, `listing_id` integer, `check_in` date, `check_out` date, `status` text, `created_at` date |

- Cities: Hanoi, Hoi An, Da Nang, Sa Pa, 6 listings each. Listing 4 has the typo `Hanio`. Listing 2 has the price `12,5`.
- Status: 283 paid, 68 pending, 49 cancelled. Bookings were made from 2020-01-01 to 2020-03-30.
- Booking 44: user 5, listing 2, created 2020-01-04, from 2020-01-12 to 2020-01-17, paid.

dbt models: `stg_users`, `stg_listings`, `stg_bookings` (views), `fct_bookings` (400 rows) and `city_revenue` (4 rows) (tables). A full `dbt build` runs 21 nodes in under a second, about 3 seconds with startup. `city_revenue` after a good build:

| city | paid_bookings | revenue |
| --- | --- | --- |
| Da Nang | 67 | 6849.50 |
| Hanoi | 72 | 4803.00 |
| Hoi An | 72 | 6507.50 |
| Sa Pa | 72 | 8268.00 |

Paid revenue is 26428.00. Paid plus pending is 31760.50. Use these numbers in lessons.

`prod`, `ci` and `dev` are schemas in one DuckDB file. `--defer` needs this: the CI connection must be able to read the production tables.

**Variants** are folders in `fixtures/variants/` that are copied over the repo. Their files are in the appendix, and `make_data.py` writes the three CSV ones: `bad_city` (listing 7 is in `Sapa Town`), `duplicate_booking` (booking 44 twice) and `orphan_booking` (booking 44 points to listing 99).

## The verifier

One class, `RepoVerifier` in `verifier/repo.py`, registered as `verifier: repo`. It reads `repo_checks` on the item: `target`, `variants` and a list of `rules`. Each rule has a `type`, a `name` (shown to the learner) and often a `message` (how to fix it).

| Rule type | What it checks |
| --- | --- |
| `data` | One value in a YAML, TOML or `.sqlfluff` file |
| `step` | A step of a job: its action or command, its inputs, its order |
| `text` | A pattern that must or must not be in the file, comments removed |
| `actionlint` | actionlint finds nothing |
| `command` | A real command in the repo: exit code and output |
| `triggers` | Whether GitHub would start the workflow for an event, branch, tag and list of files |
| `workflow` | A run of the whole workflow without Docker: the result of each job, logs, uploads |
| `query` | Rows from the DuckDB file that the learner's work produced |
| `answers` | Values that the learner wrote down |
| `act`, `act_script` | A real run in Docker with act |

Rules without `variant:` share one repo, in order, so a later rule can look at what an earlier command left behind. Rules with `variant:` and all `workflow` and `act` rules get a fresh copy.

**The main idea: prove that a check can fail.** A workflow must be green on the good repo and red on each broken variant. This catches `|| true`, a missing pipefail and a test that asserts nothing, and it accepts every correct way to write the file.

**The offline runner** (`verifier/workflow.py`) starts each job in its own empty folder. It runs `run:` steps in bash with GitHub's flags (`bash -e`, or with `-o pipefail` when the step says `shell: bash`). It knows `needs`, `if`, `matrix`, `env`, outputs, and the actions in the table above. Everything else gives the message "this exercise cannot check that". Limits:

- `matrix.include`, `matrix.exclude`, services, containers and reusable workflows are not supported.
- setup-uv, setup-python and cache do nothing, but `uv` is hidden until setup-uv ran, and ruff, pytest, sqlfluff, dbt, pre-commit and actionlint are found only through `uv run`. Every matrix run therefore uses the learner's own Python. The `step` rule checks that the version reaches setup-uv.
- `hashFiles` returns a fixed value.
- Its `uv sync` uses one shared environment in `playground/.cache/`.

`actionlint` runs with its shellcheck and pyflakes helpers off, because they depend on what else is installed. actionlint 1.7.12 does not know the inputs of `cache@v6` and other new action versions, so it does not report a typo in `with:` there. The `step` rules check those inputs.

`fixtures/bin/gh` stands in for the GitHub CLI in two exercises (`slim_job`, `release_workflow`). It refuses to work without `GH_TOKEN`, like the real one in a workflow.

**act.** The practice repo has an `.actrc` with the image, `--pull=false`, `--rm`, `--network none` and a local stand-in for setup-uv. act 0.2.99 ignores the network and stand-in lines in a project file unless it gets `--trust-project-actrc`, so every act command in the course has that flag. `--rm` removes the containers of failed runs; act keeps them otherwise. Without the trust flag, act downloads the real setup-uv and fails, because the image has no Node.

## Rules for the content

- Teach each idea before the exercise that needs it. The order below does this.
- Lessons show real output. Run the command in a lab folder and paste.
- learn_git_github already has a first `ci.yml` and a first release. Build on them, and link back.
- Do not link to the dbt course. It is private.

In the stage chapters below, `file:` in front of a block gives the path of the file in the repo. Solution blocks leave out the task comment; the smoke test does not need it, but add it if you like. "How to unpack this file", at the end, turns the blocks into files.


## Stage 0 — Setup and orientation

2 lessons, 2 exercises. Quiz: `quiz/stage0.yaml`, attached to `exit_codes`.

### 0.1 `welcome` — Why data repos need automated checks (lesson)

**Goal.** The learner can say what CI and CD are and name three kinds of mistake that a check can catch before a merge.

**Page.** `lessons/stage0/welcome.md`

**Sections.**

1. A story: An renames a column on Friday, the Monday build fails and the revenue table is stale
2. CI: the same checks, on every change, on a clean machine
3. CD: the step that puts a checked change in front of users
4. Four kinds of check in a data repo: style, unit tests, data tests, the workflow files themselves
5. What this course covers, and what it does not (no GitHub account is used; every check runs on your computer)

**Diagram.** A change travels left to right: laptop (pre-commit) → pull request (CI) → main → production (deploy). A small gate stands at each arrow, with the check that lives there.

**Worked example.** The `Hanio` typo from the city sheet. Without a check it becomes a fifth city in the revenue table. With an accepted_values test the pull request turns red.

### 0.2 `stays_tour` — The practice repo and your tools (lesson)

**Goal.** The learner can find their way around the `stays` repo, open it with `cicd-lab`, and explain what an exit code is.

**Page.** `lessons/stage0/stays_tour.md`

**Sections.**

1. The company: a small homestay booking app in Hanoi
2. The tree: `stays/`, `tests/`, `scripts/`, `warehouse/`. There is no `.github/workflows/` yet
3. How an exercise works: edit one file in `exercises/`, build the repo with `cicd-lab`, look, press `v`
4. Exit codes: `echo $?` right after a command
5. Tools in this course and their versions
6. Docker and act: only Stage 6 needs them

**Diagram.** On the left the file `exercises/stage4/first_workflow.yml`. An arrow labelled `cicd-lab` copies it into the tree of `playground/first_workflow/`, at `.github/workflows/ci.yml`.

**Worked example.** Run `ruff check .` then `echo $?` in a clean repo (prints `All checks passed!` and `0`), add an unused import, run both again (one F401 error and `1`).

### 0.3 `ready_check` — Check your tools (exercise)

**Goal.** Prove that every tool of the course is installed and can report its version.

**Lesson page.** `stays_tour`. **Learner's file goes to** `answers.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage0/ready_check.yml`

~~~~yml
# Exercise: Check your tools
#
# Goal: make sure every tool in this course works on your computer.
#
# Run each command below and write the version number next to its name.
# Write only the number, in quotes. Example: "1.2.3".
#
#     ruff --version          sqlfluff --version     pytest --version
#     pre-commit --version    dbt --version          actionlint --version
#
# dbt prints several numbers. Use the one next to "installed" under "Core".
# If a command is not found, activate the course environment first:
#     source .venv/bin/activate
#
# Check it: press v in cicd-learn.

ruff: ""
sqlfluff: ""
pytest: ""
pre-commit: ""
dbt: ""
actionlint: ""
~~~~

**Solution.** The six version numbers.

file: `solutions/stage0/ready_check.yml`

~~~~yml
ruff: "0.17.8"
sqlfluff: "4.6.1"
pytest: "9.2.0"
pre-commit: "4.7.0"
dbt: "1.12.8"
actionlint: "1.7.12"
~~~~

**Passes when all of these hold.**

- versions: each value equals the number in `<tool> --version` for ruff, sqlfluff, pytest, pre-commit, dbt, actionlint

**The untouched scaffold fails because:** Every value is an empty string, which no tool prints.

**Hints.**

file: `hints/stage0/ready_check.md`

~~~~markdown
## Hint 1

Run the commands one at a time from the course folder. Each prints a version number, sometimes with other words around it.

## Hint 2

`ruff --version` prints `ruff 0.17.8`. The line in the file becomes `ruff: "0.17.8"`. Keep the quotes: without them YAML may read a version such as 2.50 as the number 2.5.

## Hint 3

With the course's pinned versions the file is:

```yaml
ruff: "0.17.8"
sqlfluff: "4.6.1"
pytest: "9.2.0"
pre-commit: "4.7.0"
dbt: "1.12.8"
actionlint: "1.7.12"
```
~~~~

### 0.4 `exit_codes` — Read the exit codes (exercise)

**Goal.** Run the four main checks by hand and record how each one reports success or failure.

**Lesson page.** `stays_tour`. **Learner's file goes to** `answers.yml` in the practice repo. **Variants under it:** `bad_python`, `bad_city`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage0/exit_codes.yml`

~~~~yml
# Exercise: Read the exit codes
#
# Goal: run the four checks that CI will run later, and read their exit codes.
#
# Somebody left two mistakes in this copy of the repo. Build it, then run each
# check, and right after each one run: echo $?
#
#     ruff check .
#     pytest -q
#     sqlfluff lint warehouse/models
#     (cd warehouse && dbt build)
#
# Write the four exit codes as numbers. In `blocks_merge`, list the names of the
# checks that should stop this change (ruff, pytest, sqlfluff, dbt), in that order.
#
# Try it:
#     uv run cicd-lab exit_codes
#     cd playground/exit_codes
# Check it: press v in cicd-learn.

ruff:
pytest:
sqlfluff:
dbt:
blocks_merge: []
~~~~

**Solution.** ruff 1, pytest 0, sqlfluff 0, dbt 1, and blocks_merge [ruff, dbt].

file: `solutions/stage0/exit_codes.yml`

~~~~yml
ruff: 1
pytest: 0
sqlfluff: 0
dbt: 1
blocks_merge: [ruff, dbt]
~~~~

**Passes when all of these hold.**

- exit codes: the answers equal `{'ruff': 1, 'pytest': 0, 'sqlfluff': 0, 'dbt': 1, 'blocks_merge': ['ruff', 'dbt']}`

**The untouched scaffold fails because:** All values are empty.

**Hints.**

file: `hints/stage0/exit_codes.md`

~~~~markdown
## Hint 1

`echo $?` prints the exit code of the command before it. Run it straight away: any other command in between replaces the value.

## Hint 2

0 means the check passed. Anything else means it failed. Two of the four checks fail here: one about Python, one about the data.

## Hint 3

`ruff check .` finds an unused import and ends with 1. `dbt build` finds a city that is not on the list and ends with 1. The other two end with 0. So `blocks_merge: [ruff, dbt]`.
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- What CI is: checks that run on every change, on a machine that is not yours
- CI versus CD: checking a change versus getting it to production
- Exit code 0 means pass, anything else means fail, and CI looks at nothing else
- Which tool checks what: ruff, sqlfluff, pytest, dbt build, actionlint
- What the practice repo `stays` contains and where its dbt project is
- What `cicd-lab` does, and why edits go in `exercises/` and not in `playground/`


## Stage 1 — Linting Python and SQL

2 lessons, 4 exercises. Quiz: `quiz/stage1.yaml`, attached to `sqlfluff_fix`.

### 1.1 `lint_python` — Ruff: check and format (lesson)

**Goal.** The learner can run ruff's linter and formatter, read a rule code, and choose which rules a repo uses.

**Page.** `lessons/stage1/lint_python.md`

**Sections.**

1. Linter versus formatter
2. Read one ruff message: file, line, rule code, reason (one line with `--output-format concise`)
3. `ruff check --fix` and what it will not fix by itself
4. `ruff format` writes, `ruff format --check` only reports
5. The `[tool.ruff]` tables in `pyproject.toml`: line-length, target-version, lint.select, lint.per-file-ignores
6. Silencing one line with `# noqa: CODE`, and why that is the last resort

**Diagram.** One ruff message, `stays/extra.py:1:8: F401 [*] `os` imported but unused`, with a label for each part: file, line, column, rule, fixable, reason.

**Worked example.** A six-line file with an unused import and a mutable default argument. Run `ruff check`, then `--fix`, and see which of the two remains (B006).

### 1.2 `ruff_fix` — Clean a Python file (exercise)

**Goal.** Fix every lint and format problem in a file without changing what it does.

**Lesson page.** `lint_python`. **Learner's file goes to** `stays/revenue.py` in the practice repo. **Variants under it:** `revenue_tests`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage1/ruff_fix.py`

~~~~py
# Exercise: Clean a Python file
#
# Goal: make `ruff check` and `ruff format --check` pass on this file.
#
# The code works, and the tests in tests/test_revenue.py must still pass.
# Fix the cause of each message. Do not add `noqa` comments.
# Ruff can fix some of it. The rest needs you.
#
# Try it:
#     uv run cicd-lab ruff_fix
#     cd playground/ruff_fix && ruff check . && pytest -q
# Check it: press v in cicd-learn.

"""Revenue helpers."""
import sys, os
from datetime import date
from typing import Optional

def average_price(prices: list[Optional[float]]) -> float:
    """Average the prices, skipping missing ones."""
    known = [p for p in prices if p != None]
    today = date.today()
    if len(known) == 0:
        return 0.0
    return sum(known)/len(known)

def add_booking(booking_id: int, bookings: list[int] = None) -> list[int]:
    """Add one id to a list. Without a list, start a new one."""
    try:
        bookings.append(booking_id)
    except:
        bookings = [booking_id]
    return bookings
~~~~

**Solution.** Remove unused imports and the unused variable, use `is not None`, `X | None`, replace the bare except with an `is None` check, then format.

file: `solutions/stage1/ruff_fix.py`

~~~~py
"""Revenue helpers."""


def average_price(prices: list[float | None]) -> float:
    """Average the prices, skipping missing ones."""
    known = [p for p in prices if p is not None]
    if len(known) == 0:
        return 0.0
    return sum(known) / len(known)


def add_booking(booking_id: int, bookings: list[int] | None = None) -> list[int]:
    """Add one id to a list. Without a list, start a new one."""
    if bookings is None:
        bookings = []
    bookings.append(booking_id)
    return bookings
~~~~

**Passes when all of these hold.**

- ruff check: `ruff check stays/revenue.py` exits 0
- ruff format: `ruff format --check stays/revenue.py` exits 0
- tests still pass: `pytest -q tests/test_revenue.py` exits 0
- nothing silenced: no `noqa`, `ruff:`, `flake8:`, `fmt:` or `yapf:` comment anywhere in the file

**The untouched scaffold fails because:** `ruff check` reports 8 problems: E401, E711, E722, F401 (twice), F841, I001 and UP045.

**Hints.**

file: `hints/stage1/ruff_fix.md`

~~~~markdown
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
~~~~

### 1.3 `ruff_config` — Choose the ruff rules (exercise)

**Goal.** Write the ruff configuration that a whole team shares.

**Lesson page.** `lint_python`. **Learner's file goes to** `pyproject.toml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage1/ruff_config.toml`

~~~~toml
# Exercise: Choose the ruff rules
#
# Goal: put the team's ruff rules in pyproject.toml, so everybody gets the same result.
#
# At the TODO, set up ruff so that:
#   1. lines may be 88 characters long
#   2. the code targets Python 3.12
#   3. these rule families are on, and only these: E, F, I, B, UP
#   4. files in tests/ may have longer lines (ignore E501 for them, nothing else)
#
# Leave the rest of the file alone.
#
# Try it:
#     uv run cicd-lab ruff_config --variant lint_probe
#     cd playground/ruff_config && ruff check .
# Check it: press v in cicd-learn.

[project]
name = "stays"
version = "1.3.0"
description = "Data repo for a small homestay booking app in Hanoi"
requires-python = ">=3.12"
dependencies = [
    "dbt-core==1.12.8",
    "dbt-duckdb==1.12.0",
    "duckdb==2.0.1",
]

[dependency-groups]
dev = [
    "actionlint-py==1.7.12.25",
    "pre-commit==4.7.0",
    "pytest==9.2.0",
    "ruff==0.17.8",
    "sqlfluff==4.6.1",
]

[tool.uv]
package = false
exclude-newer = "2026-12-20T00:00:00Z"

# TODO: the ruff settings

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
~~~~

**Solution.** The three `[tool.ruff]` tables from hint 3.

file: `solutions/stage1/ruff_config.toml`

~~~~toml
[project]
name = "stays"
version = "1.3.0"
description = "Data repo for a small homestay booking app in Hanoi"
requires-python = ">=3.12"
dependencies = [
    "dbt-core==1.12.8",
    "dbt-duckdb==1.12.0",
    "duckdb==2.0.1",
]

[dependency-groups]
dev = [
    "actionlint-py==1.7.12.25",
    "pre-commit==4.7.0",
    "pytest==9.2.0",
    "ruff==0.17.8",
    "sqlfluff==4.6.1",
]

[tool.uv]
package = false
exclude-newer = "2026-12-20T00:00:00Z"

[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["E501"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
~~~~

**Passes when all of these hold.**

- line length: `tool.ruff.line-length` equals `88`
- Python version: `tool.ruff.target-version` equals `py312`
- clean repo passes: `ruff check .` exits 0
- B rules are on: `ruff check stays/probe.py --output-format concise` on a fresh repo with `lint_probe` exits 1, output matches `B006`
- I rules are on: `ruff check stays/probe.py --output-format concise` on a fresh repo with `lint_probe` exits 1, output matches `I001`
- UP rules are on: `ruff check stays/probe.py --output-format concise` on a fresh repo with `lint_probe` exits 1, output matches `UP006`
- only these families: `tool.ruff.lint.select` matches the regex `^\[('(E|F|I|B|UP)'(, )?){5}\]$`
- long lines in tests: `ruff check tests` on a fresh repo with `long_test` exits 0
- nothing else ignored: `tool.ruff.lint.per-file-ignores` matches the regex `^\{'[^']*tests[^']*': \['E501'\]\}$`
- no rule switched off: `tool.ruff.lint.ignore` is absent
- no extra family: `tool.ruff.lint.extend-select` is absent

**The untouched scaffold fails because:** There is no `[tool.ruff]` table, so the first rule finds nothing.

**Hints.**

file: `hints/stage1/ruff_config.md`

~~~~markdown
## Hint 1

There are two levels: `[tool.ruff]` for line length and Python version, `[tool.ruff.lint]` for the rules.

## Hint 2

The rule families go in a list called `select`. The exception for one folder goes in a table called `[tool.ruff.lint.per-file-ignores]`, where the key is a file pattern in quotes.

## Hint 3

```toml
[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["E501"]
```
~~~~

### 1.4 `lint_sql` — SQLFluff: lint SQL that has Jinja in it (lesson)

**Goal.** The learner can configure sqlfluff for a dbt project on DuckDB and fix what it reports.

**Page.** `lessons/stage1/lint_sql.md`

**Sections.**

1. What a SQL linter sees: layout, capitals, aliases, references
2. The dialect: DuckDB SQL is not Snowflake SQL
3. dbt models are templates: the jinja templater with `apply_dbt_builtins` knows `ref` and `source` without running dbt
4. Read one message: line, position, rule code, name
5. `sqlfluff lint`, `sqlfluff fix`, and what fix will not decide for you
6. The `.sqlfluff` file, section by section

**Diagram.** Three boxes: the model with `{{ ref('stg_bookings') }}`, the SQL after templating with a plain table name, and the list of rule messages. The linter reads the middle box.

**Worked example.** `SELECT city, revenue from {{ ref('city_revenue') }}` gives a CP01 message (`Keywords must be lower case.`) and an LT09 message. `sqlfluff fix` corrects it.

### 1.5 `sqlfluff_config` — Set up sqlfluff (exercise)

**Goal.** Configure sqlfluff so it can read dbt models for DuckDB and enforces lower-case keywords.

**Lesson page.** `lint_sql`. **Learner's file goes to** `.sqlfluff` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage1/sqlfluff_config.cfg`

~~~~ini
# Exercise: Set up sqlfluff
#
# Goal: write the .sqlfluff file for this dbt project.
#
#   1. The SQL is for DuckDB.
#   2. Models contain Jinja. Name the jinja templater, and set its dbt
#      builtins, which make ref() known, to true. Both are the defaults:
#      writing them down shows readers that you rely on them.
#   3. Lines may be 88 characters long.
#   4. Keywords are written in lower case.
#
# Try it:
#     uv run cicd-lab sqlfluff_config --variant bad_sql
#     cd playground/sqlfluff_config && sqlfluff lint warehouse/models
# Check it: press v in cicd-learn.

[sqlfluff]
# TODO: dialect, templater, line length

[sqlfluff:templater:jinja]
# TODO: the dbt builtins

[sqlfluff:rules:capitalisation.keywords]
# TODO: lower case
~~~~

**Solution.** Five settings in three sections, as in hint 3.

file: `solutions/stage1/sqlfluff_config.cfg`

~~~~ini
[sqlfluff]
dialect = duckdb
templater = jinja
max_line_length = 88

[sqlfluff:templater:jinja]
apply_dbt_builtins = True

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = lower
~~~~

**Passes when all of these hold.**

- dialect: `sqlfluff.dialect` equals `duckdb`
- templater: `sqlfluff.templater` equals `jinja`
- line length: `sqlfluff.max_line_length` equals `88`
- dbt builtins: `sqlfluff:templater:jinja.apply_dbt_builtins` matches the regex `(?i)^true$`
- good models pass: `sqlfluff lint warehouse/models` exits 0
- upper-case keywords fail: `sqlfluff lint warehouse/models/marts/extra.sql` on a fresh repo with `bad_sql` exits 1, output matches `CP01.*lower`

**The untouched scaffold fails because:** No dialect is set, so the first rule finds nothing and `sqlfluff lint` stops with a user error.

**Hints.**

file: `hints/stage1/sqlfluff_config.md`

~~~~markdown
## Hint 1

Three settings go under `[sqlfluff]`. The other two sections need one setting each.

## Hint 2

The names are `dialect`, `templater`, `max_line_length`, `apply_dbt_builtins` and `capitalisation_policy`.

## Hint 3

```ini
[sqlfluff]
dialect = duckdb
templater = jinja
max_line_length = 88

[sqlfluff:templater:jinja]
apply_dbt_builtins = True

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = lower
```
~~~~

### 1.6 `sqlfluff_fix` — Clean a dbt model (exercise)

**Goal.** Make a messy model pass the linter while it still returns the same rows.

**Lesson page.** `lint_sql`. **Learner's file goes to** `warehouse/models/marts/monthly_revenue.sql` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage1/sqlfluff_fix.sql`

~~~~sql
-- Exercise: Clean a dbt model
--
-- Goal: make `sqlfluff lint` pass on this model.
--
-- The model returns the paid revenue per month. It must keep the same column
-- names and the same numbers. sqlfluff fix does most of the work. Read what it
-- leaves for you: it will not choose names or qualify columns on its own.
-- Do not add `noqa` comments.
--
-- Try it:
--     uv run cicd-lab sqlfluff_fix
--     cd playground/sqlfluff_fix && sqlfluff lint warehouse/models
-- Check it: press v in cicd-learn.

SELECT date_trunc('month', b.created_at) as revenue_month,
  COUNT(*) paid_bookings, SUM(amount) AS revenue
from {{ ref('fct_bookings') }} b
INNER JOIN {{ ref('stg_users') }} guests on b.user_id = guests.user_id
WHERE status='paid'
GROUP BY 1
~~~~

**Solution.** Lower-case keywords, `as` before aliases, one column per line, `b.` in front of `amount` and `status`.

file: `solutions/stage1/sqlfluff_fix.sql`

~~~~sql
select
    date_trunc('month', b.created_at) as revenue_month,
    count(*) as paid_bookings,
    sum(b.amount) as revenue
from {{ ref('fct_bookings') }} as b
inner join {{ ref('stg_users') }} as guests on b.user_id = guests.user_id
where b.status = 'paid'
group by 1
~~~~

**Passes when all of these hold.**

- sqlfluff lint: `sqlfluff lint warehouse/models/marts/monthly_revenue.sql` exits 0
- nothing silenced: no `noqa` or `sqlfluff:` comment anywhere in the file
- model builds: `cd warehouse && dbt build --target prod --quiet --select +monthly_revenue` exits 0
- same rows: `select strftime(revenue_month, '%Y-%m'), paid_bookings, revenue from prod.monthly_revenue order by 1` on `warehouse/stays.duckdb` returns `[['2020-01', 108, '9586.00'], ['2020-02', 87, '8547.00'], ['2020-03', 88, '8295.00']]`

**The untouched scaffold fails because:** `sqlfluff lint` reports AL01, AL02, CP01, CP03, LT01, LT02, LT09 and RF02. `sqlfluff fix` leaves only the two RF02 messages.

**Hints.**

file: `hints/stage1/sqlfluff_fix.md`

~~~~markdown
## Hint 1

From the course folder, run `sqlfluff fix --config fixtures/stays/.sqlfluff exercises/stage1/sqlfluff_fix.sql`. It fixes everything except two problems.

## Hint 2

The rule RF02 says a column needs its table name when the query has more than one table. Which table do `amount` and `status` come from?

## Hint 3

Write `sum(b.amount)` and `b.status`, add `as` before every alias, and use lower case for keywords. `sqlfluff fix` handles the line breaks.
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- A linter reads code without running it; a formatter rewrites its layout
- `ruff check` versus `ruff format --check`, and why CI uses `--check`
- What the rule families E, F, I, B and UP look for
- Safe fixes (`--fix`) versus unsafe fixes, and why a mutable default argument is a bug
- Why sqlfluff needs a dialect, and what the jinja templater with dbt builtins does
- `sqlfluff lint` versus `sqlfluff fix`
- Why the rules live in a file in the repo and not in each person's editor


## Stage 2 — Pre-commit hooks

2 lessons, 4 exercises. Quiz: `quiz/stage2.yaml`, attached to `hook_blocks_commit`.

### 2.1 `hook_basics` — What a pre-commit hook does (lesson)

**Goal.** The learner can explain when a hook runs, install it, and read its output.

**Page.** `lessons/stage2/hook_basics.md`

**Sections.**

1. A hook is a script that git runs at a certain moment
2. The pre-commit tool: one YAML file, many hooks
3. `pre-commit install`, and what appears in `.git/hooks/pre-commit`
4. What happens on `git commit`: staged files in, pass or stop
5. A hook that changes a file also fails, so you can look and stage again
6. `repo: local` with `language: unsupported`: use the tools you already have (`system` is the old name for `unsupported`)

**Diagram.** `git commit` on the left, the hook as a gate in the middle with ruff and sqlfluff inside, and the new commit on the right. A red arrow goes back from the gate to the staging area.

**Worked example.** A `.pre-commit-config.yaml` with one local ruff hook. Commit a file with an unused import and read the `Failed` block: hook id, exit code, message.

### 2.2 `first_hooks` — Write your first hooks (exercise)

**Goal.** Configure two local hooks that run ruff's linter and its formatter check on Python files.

**Lesson page.** `hook_basics`. **Learner's file goes to** `.pre-commit-config.yaml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage2/first_hooks.yaml`

~~~~yaml
# Exercise: Write your first hooks
#
# Goal: run ruff before every commit.
#
# The first hook is written for you. Add a second one with the id `ruff-format`.
# It must report files that are not formatted, without changing them.
# Give both hooks `types: [python]`, so that they get only Python files.
#
# Try it:
#     uv run cicd-lab first_hooks --variant bad_format
#     cd playground/first_hooks && pre-commit run --all-files
# Check it: press v in cicd-learn.

repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --force-exclude
        language: unsupported
        # TODO: Python files only
      # TODO: the ruff-format hook
~~~~

**Solution.** Add `types: [python]` to ruff-check and a ruff-format hook with `entry: ruff format --check --force-exclude`.

file: `solutions/stage2/first_hooks.yaml`

~~~~yaml
repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --force-exclude
        language: unsupported
        types: [python]
      - id: ruff-format
        name: ruff format
        entry: ruff format --check --force-exclude
        language: unsupported
        types: [python]
~~~~

**Passes when all of these hold.**

- config is valid: `pre-commit validate-config` exits 0
- ruff-check gets Python files: `repos.local.hooks.ruff-check.types` equals `['python']`
- ruff-format gets Python files: `repos.local.hooks.ruff-format.types` equals `['python']`
- clean repo passes: `pre-commit run --all-files` exits 0
- lint problem is caught: `pre-commit run ruff-check --all-files` on a fresh repo with `bad_python` exits 1, output matches `F401`
- format problem is caught: `pre-commit run ruff-format --all-files` on a fresh repo with `bad_format` exits 1, output matches `would be reformatted`

**The untouched scaffold fails because:** ruff-check has no `types` and ruff-format does not exist.

**Hints.**

file: `hints/stage2/first_hooks.md`

~~~~markdown
## Hint 1

The second hook has the same five keys as the first. Copy it and change what differs.

## Hint 2

The command that only reports is `ruff format --check`. Without `--check`, ruff rewrites the file.

## Hint 3

```yaml
      - id: ruff-format
        name: ruff format
        entry: ruff format --check --force-exclude
        language: unsupported
        types: [python]
```

Add `types: [python]` to the first hook too.
~~~~

### 2.3 `sql_hook` — Add a SQL hook with a scope (exercise)

**Goal.** Limit a hook to the folder it is meant for with a `files` pattern.

**Lesson page.** `hook_basics`. **Learner's file goes to** `.pre-commit-config.yaml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage2/sql_hook.yaml`

~~~~yaml
# Exercise: Add a SQL hook with a scope
#
# Goal: lint SQL before every commit, but only the dbt models.
#
# Add a local hook with the id `sqlfluff-lint` that runs `sqlfluff lint`.
# It must check .sql files in warehouse/models/ and leave the others alone:
# people keep rough queries in warehouse/analyses/, and that is fine.
#
# Try it:
#     uv run cicd-lab sql_hook --variant messy_analysis
#     cd playground/sql_hook && pre-commit run --all-files
# Check it: press v in cicd-learn.

repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --force-exclude
        language: unsupported
        types: [python]
      # TODO: the sqlfluff-lint hook
~~~~

**Solution.** A five-key hook with `files: ^warehouse/models/.*\.sql$`.

file: `solutions/stage2/sql_hook.yaml`

~~~~yaml
repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --force-exclude
        language: unsupported
        types: [python]
      - id: sqlfluff-lint
        name: sqlfluff lint
        entry: sqlfluff lint
        language: unsupported
        files: ^warehouse/models/.*\.sql$
~~~~

**Passes when all of these hold.**

- config is valid: `pre-commit validate-config` exits 0
- hook exists: `repos.local.hooks.sqlfluff-lint` exists
- clean repo passes: `pre-commit run --all-files --verbose` exits 0, output matches `(?s)sqlfluff.*Passed`
- bad model is caught: `pre-commit run sqlfluff-lint --all-files` on a fresh repo with `bad_sql` exits 1, output matches `CP01`
- analyses are left alone: `pre-commit run sqlfluff-lint --all-files` on a fresh repo with `messy_analysis` exits 0

**The untouched scaffold fails because:** The hook does not exist.

**Hints.**

file: `hints/stage2/sql_hook.md`

~~~~markdown
## Hint 1

pre-commit gives a hook the names of the files that match. Two keys decide which: `types` and `files`.

## Hint 2

`files` is a regular expression, matched against the path from the top of the repo. Start it with `^` and end it with `\.sql$`.

## Hint 3

```yaml
      - id: sqlfluff-lint
        name: sqlfluff lint
        entry: sqlfluff lint
        language: unsupported
        files: ^warehouse/models/.*\.sql$
```
~~~~

### 2.4 `hook_repos` — Hooks from other repos, and their limits (lesson)

**Goal.** The learner can use published hooks with a pinned version and knows why hooks do not replace CI.

**Page.** `lessons/stage2/hook_repos.md`

**Sections.**

1. `repo`, `rev`, `hooks`: where the hook comes from, which version, which ids
2. Pin `rev` to a tag. Tags differ: ruff uses `v0.17.8`, sqlfluff uses `4.6.1` with no `v`
3. The first run downloads each hook repo and builds an environment for it, so it needs the internet
4. `pre-commit autoupdate` moves every `rev` to the latest tag
5. Useful small hooks: check-yaml, check-added-large-files, detect-private-key
6. Anybody can skip hooks with `git commit --no-verify`. The same checks must run in CI

**Diagram.** A `.pre-commit-config.yaml` with three `repo` blocks. An arrow goes from each `rev` to a tag on that project's tag list.

**Worked example.** The three-repo config of this stage, read line by line, with `args: [--maxkb=500]` on the large-file hook: a 700 KB CSV is stopped.

### 2.5 `pinned_hooks` — Pin hooks from other repos (exercise)

**Goal.** Fix the versions and settings of three published hook repos.

**Lesson page.** `hook_repos`. **Learner's file goes to** `.pre-commit-config.yaml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage2/pinned_hooks.yaml`

~~~~yaml
# Exercise: Pin hooks from other repos
#
# Goal: repair this config, so that everybody runs the same published hooks.
#
#   1. `rev` must be a tag, not a branch:
#        pre-commit-hooks   v6.0.0
#        ruff-pre-commit    v0.17.8
#        sqlfluff           version 4.6.1 (look at how this project writes its tags)
#   2. Add the hooks `detect-private-key` and `check-added-large-files` to the
#      first repo. Large files are those over 500 KB: pass --maxkb=500.
#   3. In the ruff repo, `ruff` is an old name. Use `ruff-check`, and add
#      `ruff-format` after it.
#
# This exercise reads your file. It does not download the hooks.
#
# Try it:
#     uv run cicd-lab pinned_hooks
#     cd playground/pinned_hooks && pre-commit validate-config
# Check it: press v in cicd-learn.

repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: main
    hooks:
      - id: check-yaml
      # TODO: two more hooks
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: main
    hooks:
      - id: ruff
  - repo: https://github.com/sqlfluff/sqlfluff
    rev: v4.6.1
    hooks:
      - id: sqlfluff-lint
        files: ^warehouse/models/
~~~~

**Solution.** Three pinned tags, two extra hooks, the new ruff ids.

file: `solutions/stage2/pinned_hooks.yaml`

~~~~yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v6.0.0
    hooks:
      - id: check-yaml
      - id: detect-private-key
      - id: check-added-large-files
        args: [--maxkb=500]
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.17.8
    hooks:
      - id: ruff-check
      - id: ruff-format
  - repo: https://github.com/sqlfluff/sqlfluff
    rev: 4.6.1
    hooks:
      - id: sqlfluff-lint
        files: ^warehouse/models/
~~~~

**Passes when all of these hold.**

- config is valid: `pre-commit validate-config` exits 0
- pre-commit-hooks version: `repos.https://github.com/pre-commit/pre-commit-hooks.rev` equals `v6.0.0`
- ruff version: `repos.https://github.com/astral-sh/ruff-pre-commit.rev` equals `v0.17.8`
- sqlfluff version: `repos.https://github.com/sqlfluff/sqlfluff.rev` equals `4.6.1`
- private keys: `repos.https://github.com/pre-commit/pre-commit-hooks.hooks.detect-private-key` exists
- large files: `repos.https://github.com/pre-commit/pre-commit-hooks.hooks.check-added-large-files.args` equals `['--maxkb=500']`
- ruff hooks: `repos.https://github.com/astral-sh/ruff-pre-commit.hooks` equals `[{'id': 'ruff-check'}, {'id': 'ruff-format'}]`

**The untouched scaffold fails because:** `rev: main` is a branch, `v4.6.1` is not a tag of sqlfluff, and the extra hooks are missing.

**Hints.**

file: `hints/stage2/pinned_hooks.md`

~~~~markdown
## Hint 1

A branch such as `main` moves, so two people can get different hooks. A tag stays the same.

## Hint 2

sqlfluff's tags are `4.6.0`, `4.6.1` and so on, with no `v`. Options for a hook go in a list called `args`.

## Hint 3

```yaml
      - id: detect-private-key
      - id: check-added-large-files
        args: [--maxkb=500]
```

The three `rev` values are `v6.0.0`, `v0.17.8` and `4.6.1`. The ruff hooks are `ruff-check`, then `ruff-format`.
~~~~

### 2.6 `hook_blocks_commit` — Watch a hook stop a commit (exercise)

**Goal.** Install the hook, see it stop a bad commit, fix the cause and commit.

**Lesson page.** `hook_basics`. **Learner's file goes to** `try_hook.sh` in the practice repo. **Variants under it:** `local_hooks`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage2/hook_blocks_commit.sh`

~~~~sh
# Exercise: Watch a hook stop a commit
#
# Goal: write the commands that install the hook, and that fix the commit it stops.
#
# This script runs in a repo that has a ruff hook in .pre-commit-config.yaml,
# but nobody ran the install step in this clone. Fill in the two TODOs.
# Do not use --no-verify or SKIP.
#
# Try it:
#     uv run cicd-lab hook_blocks_commit
#     cd playground/hook_blocks_commit && bash try_hook.sh; git log --oneline
# Check it: press v in cicd-learn.

set -e

# TODO 1: install the hook in this clone

printf 'import os\n\n\ndef greet(name):\n    return f"xin chao {name}"\n' > stays/greet.py
git add stays/greet.py
if git commit -m "Add greeting"; then
    echo "the commit went through"
else
    echo "the hook stopped the commit"
    # TODO 2: let ruff fix the file, stage it, and commit with the same message
fi
~~~~

**Solution.** `pre-commit install`, then ruff --fix, git add, git commit.

file: `solutions/stage2/hook_blocks_commit.sh`

~~~~sh
set -e

pre-commit install

printf 'import os\n\n\ndef greet(name):\n    return f"xin chao {name}"\n' > stays/greet.py
git add stays/greet.py
if git commit -m "Add greeting"; then
    echo "the commit went through"
else
    echo "the hook stopped the commit"
    ruff check --fix stays/greet.py
    git add stays/greet.py
    git commit -m "Add greeting"
fi
~~~~

**Passes when all of these hold.**

- hook stops the bad commit: `bash try_hook.sh` exits 0, output matches `the hook stopped the commit`
- hook is installed: `grep -q pre-commit .git/hooks/pre-commit` exits 0
- fixed file is committed: `git show HEAD:stays/greet.py | head -3; git log -1 --format=%s` exits 0, output matches `\A(?![\s\S]*import os)[\s\S]*^Add greeting$`
- hook is not skipped: the file (comments removed) does not match `--no-verify|\bSKIP=|commit -\w*n`

**The untouched scaffold fails because:** Without the install step the bad commit goes through, so the expected line is never printed.

**Hints.**

file: `hints/stage2/hook_blocks_commit.md`

~~~~markdown
## Hint 1

One command installs the hook. It writes `.git/hooks/pre-commit`. You need it once per clone.

## Hint 2

After the hook stops the commit, the file is still staged with the mistake in it. Fix the file, stage the new version, then commit again.

## Hint 3

TODO 1: `pre-commit install`

TODO 2:

```bash
ruff check --fix stays/greet.py
git add stays/greet.py
git commit -m "Add greeting"
```
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- What a git hook is and when the pre-commit hook runs
- `pre-commit install` writes a script into `.git/hooks`, once per clone
- By default only staged files are checked; `--all-files` checks everything
- `repo: local` hooks versus hooks from another repo
- Why `rev` must be a tag or commit and not a branch name
- What `files`, `types` and `args` do
- `--no-verify` skips the hooks, so CI must run the same checks


## Stage 3 — Tests for data code

2 lessons, 4 exercises. Quiz: `quiz/stage3.yaml`, attached to `test_markers`.

### 3.1 `tests_that_fail` — Tests that can fail (lesson)

**Goal.** The learner can write a small pytest test for a cleaning function and check that it fails when the code is wrong.

**Page.** `lessons/stage3/tests_that_fail.md`

**Sections.**

1. Anatomy of a test: prepare, call, compare
2. Weak tests: `assert result` and `assert result > 0` let wrong answers through
3. Edge cases in data code: empty, missing, same day, wrong order, odd spelling
4. `pytest.raises`: the function must refuse bad input
5. `parametrize`: a table of inputs and expected outputs
6. Break the code on purpose, run the test, put it back

**Diagram.** One function `count_nights` with two bugs drawn as dents. A weak test (a net with big holes) lets both through. A sharp test (fine net) catches them.

**Worked example.** `count_nights(date(2020, 1, 12), date(2020, 1, 17))` is 5. Change the function to return one more, and show which of two tests notices.

### 3.2 `write_tests` — Test the night counter (exercise)

**Goal.** Write tests that pass on correct code and fail on two buggy versions.

**Lesson page.** `tests_that_fail`. **Learner's file goes to** `tests/test_nights.py` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage3/write_tests.py`

~~~~py
# Exercise: Test the night counter
#
# Goal: write tests for count_nights in stays/clean.py that catch real bugs.
#
# The test below passes, but it also passes when the function is wrong.
# Write tests that check:
#   1. booking 44: check-in 2020-01-12, check-out 2020-01-17, is exactly 5 nights
#   2. a check-out on the same day as the check-in raises ValueError
#
# The verifier runs your tests on the correct code, then on two broken copies.
# They must pass on the first and fail on both of the others.
#
# Try it:
#     uv run cicd-lab write_tests --variant bug_nights_plus_one
#     cd playground/write_tests && pytest -q tests/test_nights.py
# Check it: press v in cicd-learn.

from datetime import date

from stays.clean import count_nights


def test_count_nights():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) > 0
~~~~

**Solution.** An exact comparison and a `pytest.raises` test.

file: `solutions/stage3/write_tests.py`

~~~~py
from datetime import date

import pytest

from stays.clean import count_nights


def test_booking_44_is_five_nights():
    assert count_nights(date(2020, 1, 12), date(2020, 1, 17)) == 5


def test_same_day_is_refused():
    with pytest.raises(ValueError):
        count_nights(date(2020, 1, 12), date(2020, 1, 12))
~~~~

**Passes when all of these hold.**

- pass on correct code: `pytest -q tests/test_nights.py` exits 0
- catch one night too many: `pytest -q tests/test_nights.py` on a fresh repo with `bug_nights_plus_one` exits 1
- catch a zero-night booking: `pytest -q tests/test_nights.py` on a fresh repo with `bug_nights_same_day` exits 1

**The untouched scaffold fails because:** The given test passes on both buggy versions.

**Hints.**

file: `hints/stage3/write_tests.md`

~~~~markdown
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
~~~~

### 3.3 `parametrize` — One test, many cities (exercise)

**Goal.** Cover several input shapes with one parametrized test.

**Lesson page.** `tests_that_fail`. **Learner's file goes to** `tests/test_cities.py` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage3/parametrize.py`

~~~~py
# Exercise: One test, many cities
#
# Goal: test clean_city with a table of cases instead of copied tests.
#
# Turn the test into one parametrized test with at least 5 cases. The cases must
# cover: a typo with a capital letter (Hanio), extra spaces inside or around a
# name, a name in lower case, and a name that is already correct.
#
# The verifier runs your test on the correct code, then on three broken copies.
#
# Try it:
#     uv run cicd-lab parametrize --variant bug_city_spaces
#     cd playground/parametrize && pytest -q tests/test_cities.py
# Check it: press v in cicd-learn.

from stays.clean import clean_city


# TODO: one test, a table of cases
def test_clean_city():
    assert clean_city("hanio") == "Hanoi"
~~~~

**Solution.** Five or more `(raw, expected)` pairs.

file: `solutions/stage3/parametrize.py`

~~~~py
import pytest

from stays.clean import clean_city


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
~~~~

**Passes when all of these hold.**

- uses parametrize: the file (comments removed) matches `@pytest\.mark\.parametrize`
- at least 5 cases pass: `pytest -q tests/test_cities.py` exits 0, output matches `^([5-9]|\d{2,}) passed`
- catch a missed capital: `pytest -q tests/test_cities.py` on a fresh repo with `bug_city_case` exits 1
- catch extra spaces: `pytest -q tests/test_cities.py` on a fresh repo with `bug_city_spaces` exits 1
- catch lower case: `pytest -q tests/test_cities.py` on a fresh repo with `bug_city_title` exits 1

**The untouched scaffold fails because:** There is no parametrize decorator and only one case.

**Hints.**

file: `hints/stage3/parametrize.md`

~~~~markdown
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
~~~~

### 3.4 `tests_for_sql` — Test SQL, and choose which tests run (lesson)

**Goal.** The learner can test a query on a small in-memory table and can keep slow tests out of the quick run.

**Page.** `lessons/stage3/tests_for_sql.md`

**Sections.**

1. Make a tiny table with an answer you can work out by hand
2. A pytest fixture that gives each test a fresh `duckdb.connect()` in memory
3. Include the row that must not count: a pending booking
4. Markers: name a group of tests, select it with `-m`
5. `addopts` and `--strict-markers` in `pyproject.toml`
6. Exit code 5: CI goes red when no test was found

**Diagram.** A three-row bookings table (paid 100, paid 50, pending 70) goes into the query. Out comes one number, 150. A crossed-out 220 shows the version that counts pending rows.

**Worked example.** The linh, hoa and bao argument in small: is revenue 150 or 220? The test writes the answer down.

### 3.5 `query_test` — Test a revenue query (exercise)

**Goal.** Test a SQL query on an in-memory DuckDB table with rows chosen to expose mistakes.

**Lesson page.** `tests_for_sql`. **Learner's file goes to** `tests/test_queries.py` in the practice repo. **Variants under it:** `queries`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage3/query_test.py`

~~~~py
# Exercise: Test a revenue query
#
# Goal: test PAID_REVENUE in stays/queries.py on a table you control.
#
# The query reads a table `bookings` with the columns city, amount and status.
# Only paid bookings count as revenue.
#
# Fill the in-memory table with a few rows, run the query, and compare the result
# with the numbers you worked out by hand. Choose the rows so that the test fails if:
#   - pending bookings are counted
#   - the query takes the largest amount instead of the sum
#
# Try it:
#     uv run cicd-lab query_test --variant bug_counts_pending
#     cd playground/query_test && pytest -q tests/test_queries.py
# Check it: press v in cicd-learn.

import duckdb
import pytest

from stays.queries import PAID_REVENUE


@pytest.fixture
def con():
    con = duckdb.connect()  # in memory, gone after the test
    con.execute("create table bookings (city text, amount integer, status text)")
    yield con
    con.close()


def test_paid_revenue(con):
    con.execute("insert into bookings values ('Hanoi', 100, 'paid')")
    # TODO: more rows, then compare with the answer you worked out
    assert con.execute(PAID_REVENUE).fetchall()
~~~~

**Solution.** Two paid rows and one pending row for one city, exact comparison.

file: `solutions/stage3/query_test.py`

~~~~py
import duckdb
import pytest

from stays.queries import PAID_REVENUE


@pytest.fixture
def con():
    con = duckdb.connect()  # in memory, gone after the test
    con.execute("create table bookings (city text, amount integer, status text)")
    yield con
    con.close()


def test_paid_revenue(con):
    con.execute(
        """
        insert into bookings values
            ('Hanoi', 100, 'paid'),
            ('Hanoi', 50, 'paid'),
            ('Hanoi', 70, 'pending'),
            ('Sa Pa', 30, 'paid')
        """
    )
    assert con.execute(PAID_REVENUE).fetchall() == [("Hanoi", 150), ("Sa Pa", 30)]
~~~~

**Passes when all of these hold.**

- pass on the correct query: `pytest -q tests/test_queries.py` exits 0
- catch pending rows: `pytest -q tests/test_queries.py` on a fresh repo with `bug_counts_pending` exits 1
- catch max instead of sum: `pytest -q tests/test_queries.py` on a fresh repo with `bug_max_not_sum` exits 1

**The untouched scaffold fails because:** With one paid row and a truthiness check, both buggy queries pass.

**Hints.**

file: `hints/stage3/query_test.md`

~~~~markdown
## Hint 1

With one row, the sum and the largest amount are the same number. How many paid rows does one city need?

## Hint 2

Give Hanoi two paid rows and one pending row. `fetchall()` returns a list of tuples, ordered by city.

## Hint 3

Insert `('Hanoi', 100, 'paid'), ('Hanoi', 50, 'paid'), ('Hanoi', 70, 'pending')` and write:

```python
assert con.execute(PAID_REVENUE).fetchall() == [("Hanoi", 150)]
```
~~~~

### 3.6 `test_markers` — Keep slow tests out of the quick run (exercise)

**Goal.** Configure a marker so that slow tests run only when asked for, and typos in markers are errors.

**Lesson page.** `tests_for_sql`. **Learner's file goes to** `pyproject.toml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage3/test_markers.toml`

~~~~toml
# Exercise: Keep slow tests out of the quick run
#
# Goal: a plain `pytest` run skips slow tests, and `pytest -m slow` runs them.
#
# In [tool.pytest.ini_options]:
#   1. register a marker named `slow`, with a short description
#   2. add options so that every run leaves out slow tests
#   3. add the option that turns an unknown marker into an error, so a typo such
#      as @pytest.mark.slwo cannot hide a test
#
# Keep testpaths and pythonpath as they are.
#
# Try it:
#     uv run cicd-lab test_markers --variant slow_tests
#     cd playground/test_markers && pytest -q; pytest -q -m slow
# Check it: press v in cicd-learn.

[project]
name = "stays"
version = "1.3.0"
description = "Data repo for a small homestay booking app in Hanoi"
requires-python = ">=3.12"
dependencies = [
    "dbt-core==1.12.8",
    "dbt-duckdb==1.12.0",
    "duckdb==2.0.1",
]

[dependency-groups]
dev = [
    "actionlint-py==1.7.12.25",
    "pre-commit==4.7.0",
    "pytest==9.2.0",
    "ruff==0.17.8",
    "sqlfluff==4.6.1",
]

[tool.uv]
package = false
exclude-newer = "2026-12-20T00:00:00Z"

[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
# TODO: the marker and the options
~~~~

**Solution.** `markers` with slow, and `addopts` with --strict-markers and -m "not slow".

file: `solutions/stage3/test_markers.toml`

~~~~toml
[project]
name = "stays"
version = "1.3.0"
description = "Data repo for a small homestay booking app in Hanoi"
requires-python = ">=3.12"
dependencies = [
    "dbt-core==1.12.8",
    "dbt-duckdb==1.12.0",
    "duckdb==2.0.1",
]

[dependency-groups]
dev = [
    "actionlint-py==1.7.12.25",
    "pre-commit==4.7.0",
    "pytest==9.2.0",
    "ruff==0.17.8",
    "sqlfluff==4.6.1",
]

[tool.uv]
package = false
exclude-newer = "2026-12-20T00:00:00Z"

[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
markers = ["slow: reads every booking, runs on main only"]
addopts = ["--strict-markers", "-m", "not slow"]
~~~~

**Passes when all of these hold.**

- quick run leaves out slow tests: `pytest -q` on a fresh repo with `slow_tests` exits 0, output matches `^2 passed, 1 deselected`
- slow tests run on request: `pytest -q -m slow` on a fresh repo with `slow_tests` exits 0, output matches `^1 passed, 2 deselected`
- unknown marker is an error: `pytest -q` on a fresh repo with `typo_marker` exits with any code but 0, output matches `slwo.* not found in `markers``
- no warnings: `pytest -q -W error` on a fresh repo with `slow_tests` exits 0

**The untouched scaffold fails because:** The slow test runs with the others, so nothing is deselected.

**Hints.**

file: `hints/stage3/test_markers.md`

~~~~markdown
## Hint 1

Two new keys: `markers` is a list of names with descriptions, and `addopts` holds options that pytest adds to every run.

## Hint 2

The option that selects by marker is `-m`. On the command line it would be `pytest -m "not slow"`. The option for unknown markers is `--strict-markers`.

## Hint 3

```toml
markers = ["slow: reads every booking"]
addopts = ["--strict-markers", "-m", "not slow"]
```

A later `-m slow` on the command line wins over the one in `addopts`.
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- What a unit test checks that a linter cannot
- A test is useful only if it fails when the code is wrong
- `pytest.raises` for inputs that must be refused
- One test, many cases: `pytest.mark.parametrize`
- Testing SQL on a tiny in-memory DuckDB table with known answers
- pytest exit codes: 0 all passed, 1 some failed, 5 no tests found
- Markers: keep slow tests out of the quick run, and `--strict-markers` against typos


## Stage 4 — Anatomy of a workflow

3 lessons, 4 exercises. Quiz: `quiz/stage4.yaml`, attached to `honest_checks`.

### 4.1 `workflow_anatomy` — The parts of a workflow file (lesson)

**Goal.** The learner can name every part of a workflow file and write a one-job workflow that runs real checks.

**Page.** `lessons/stage4/workflow_anatomy.md`

**Sections.**

1. One file per workflow in `.github/workflows/`
2. Event → workflow → jobs → steps
3. `uses:` runs a published action, `run:` runs shell commands
4. The runner starts empty: checkout, then install, then check
5. `uv sync --locked` installs the exact versions in `uv.lock` and fails if the lock file is out of date
6. Action versions: `@v7` follows a major version, `@v10.4.2` is one release. setup-uv publishes no `v10` tag, so write the full number
7. How this course checks workflows without GitHub: actionlint, then a small local runner that starts each job in an empty folder

**Diagram.** Nested boxes: the workflow file contains `on:` and `jobs:`, the job `check` contains `runs-on:` and `steps:`, and the steps are a numbered list. Next to it, the runner machine filling up step by step.

**Worked example.** A seven-step `ci.yml` for the stays repo, with the output of each step beside it.

### 4.2 `first_workflow` — A workflow that checks Python (exercise)

**Goal.** Write a one-job workflow that lints, checks formatting and runs tests on every pull request.

**Lesson page.** `workflow_anatomy`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage4/first_workflow.yml`

~~~~yml
# Exercise: A workflow that checks Python
#
# Goal: run the Python checks on every pull request and on every push to main.
#
# Complete the job `check`. After the install step it must run, in this order:
#   1. ruff's linter on the whole repo
#   2. ruff's formatter, in the mode that only reports
#   3. pytest
#
# Start each command with `uv run`, so it uses the versions from uv.lock.
# A pull request into any branch starts the workflow. A push starts it on main only.
#
# Try it:
#     uv run cicd-lab first_workflow
#     cd playground/first_workflow && actionlint
# Check it: press v in cicd-learn.

name: CI
on:
  pull_request:
  # TODO: pushes to main

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      # TODO: copy the repo onto the runner
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      # TODO: the three checks
~~~~

**Solution.** A push filter, the checkout step and three run steps.

file: `solutions/stage4/first_workflow.yml`

~~~~yml
name: CI
on:
  pull_request:
  push:
    branches: [main]

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- starts on a pull request: event `pull_request`, branch `main`: the workflow starts
- starts on a pull request into any branch: event `pull_request`, branch `release`: the workflow starts
- starts on a push to main: event `push`, branch `main`: the workflow starts
- stays quiet on other pushes: event `push`, branch `fix-typo`: the workflow does not start
- clean repo is green: offline run, event `push`: `check` success; log of `check` matches `2 passed`
- lint problem is red: offline run, event `push` on a fresh repo with `bad_python`: `check` failure; log of `check` matches `F401`
- format problem is red: offline run, event `push` on a fresh repo with `bad_format`: `check` failure; log of `check` matches `would be reformatted`
- broken test is red: offline run, event `push` on a fresh repo with `bad_test`: `check` failure; log of `check` matches `1 failed`

**The untouched scaffold fails because:** There is no push trigger, no checkout, and no check.

**Hints.**

file: `hints/stage4/first_workflow.md`

~~~~markdown
## Hint 1

The runner is empty. Without the checkout action there is no `uv.lock` to install from.

## Hint 2

Under `on:`, `push:` takes a `branches:` list. Each check is its own `- run:` step.

## Hint 3

```yaml
on:
  pull_request:
  push:
    branches: [main]
```

First step: `- uses: actions/checkout@v7`. Last three steps:

```yaml
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest
```
~~~~

### 4.3 `triggers` — Choose when a workflow runs (lesson)

**Goal.** The learner can combine events with branch and path filters and knows what a skipped workflow does to a required check.

**Page.** `lessons/stage4/triggers.md`

**Sections.**

1. `push`: `branches` is the branch you pushed to. `pull_request`: `branches` is the branch you want to merge into
2. `paths`: run only when certain files change. `*` stops at a slash, `**` does not, `!` takes files out again. Order matters
3. Filters combine: branch and path must both match
4. `schedule`: cron in UTC by default. 02:00 UTC is 09:00 in Hanoi
5. `workflow_dispatch`: a button to run it by hand
6. The trap: a workflow skipped by a path filter leaves its check at Pending. If that check is required, the pull request cannot merge

**Diagram.** A list of changed files falls through two sieves, `branches` and `paths`. What comes out at the bottom starts the workflow. A file `warehouse/README.md` is caught by the `!` pattern.

**Worked example.** Three pull requests (a model change, a README change, a Python change), and which of them starts `warehouse.yml`.

### 4.4 `trigger_rules` — Run only when it matters (exercise)

**Goal.** Combine branch, path, schedule and manual triggers in one workflow.

**Lesson page.** `triggers`. **Learner's file goes to** `.github/workflows/warehouse.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage4/trigger_rules.yml`

~~~~yml
# Exercise: Run only when it matters
#
# Goal: write the `on:` block for a workflow that tests the warehouse.
#
# It must start:
#   1. for pull requests into main that change something in warehouse/,
#      but not if only .md files changed there
#   2. every day at 09:00 in Hanoi. Hanoi is 7 hours ahead of UTC.
#      Write the cron line in UTC
#   3. by hand, from a button
#
# It must not start on pushes. Leave the job alone.
#
# Try it:
#     uv run cicd-lab trigger_rules
#     cd playground/trigger_rules && actionlint
# Check it: press v in cicd-learn.

name: Warehouse
on:
  pull_request:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build
        working-directory: warehouse
~~~~

**Solution.** branches, two path patterns, cron `0 2 * * *`, workflow_dispatch.

file: `solutions/stage4/trigger_rules.yml`

~~~~yml
name: Warehouse
on:
  pull_request:
    branches: [main]
    paths:
      - "warehouse/**"
      - "!warehouse/**/*.md"
  schedule:
    - cron: "0 2 * * *"
  workflow_dispatch:

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build
        working-directory: warehouse
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- a changed model starts it: event `pull_request`, branch `main`, files `['warehouse/models/marts/city_revenue.sql']`: the workflow starts
- a changed seed starts it: event `pull_request`, branch `main`, files `['README.md', 'warehouse/seeds/raw_users.csv']`: the workflow starts
- Python only does not: event `pull_request`, branch `main`, files `['stays/clean.py']`: the workflow does not start
- docs only do not: event `pull_request`, branch `main`, files `['warehouse/README.md', 'warehouse/models/notes.md']`: the workflow does not start
- docs plus a model do: event `pull_request`, branch `main`, files `['warehouse/README.md', 'warehouse/dbt_project.yml']`: the workflow starts
- another base branch does not: event `pull_request`, branch `release`, files `['warehouse/dbt_project.yml']`: the workflow does not start
- a push does not: event `push`, branch `main`, files `['warehouse/dbt_project.yml']`: the workflow does not start
- daily at 02:00 UTC: `on.schedule.0.cron` matches the regex `^0?0 0?2 \* \* \*$`
- time is in UTC: `on.schedule.0.timezone` is absent or UTC
- manual run: event `workflow_dispatch`: the workflow starts

**The untouched scaffold fails because:** A bare `pull_request:` starts for every file and every base branch.

**Hints.**

file: `hints/stage4/trigger_rules.md`

~~~~markdown
## Hint 1

Four things go under `on:`: `pull_request` with two filters, `schedule`, and `workflow_dispatch` with nothing after the colon.

## Hint 2

`paths` is a list. A pattern that starts with `!` takes files out again, and it must come after the pattern that let them in. Put quotes around it: `!` means something else to YAML. For the time, subtract 7 hours.

## Hint 3

```yaml
on:
  pull_request:
    branches: [main]
    paths:
      - "warehouse/**"
      - "!warehouse/**/*.md"
  schedule:
    - cron: "0 2 * * *"
  workflow_dispatch:
```
~~~~

### 4.5 `fix_workflow` — Repair a broken workflow (exercise)

**Goal.** Use actionlint's messages to find and fix the mistakes in a workflow.

**Lesson page.** `workflow_anatomy`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage4/fix_workflow.yml`

~~~~yml
# Exercise: Repair a broken workflow
#
# Goal: make actionlint report nothing, and make both jobs do their work.
#
# This workflow has 5 mistakes. GitHub would refuse it. Run actionlint, read the
# line number and the message, fix one mistake, and run it again. It prints six
# messages, because one of the mistakes causes two.
#
# Do not rename or delete the jobs. `test` must still wait for `lint`.
#
# Try it:
#     uv run cicd-lab fix_workflow
#     cd playground/fix_workflow && actionlint
# Check it: press v in cicd-learn.

name: CI
on:
  pull_requests:
    branches: [main]

jobs:
  lint:
    runs_on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .

  test:
    needs: linter
    runs-on: ubuntu-latest
    env:
      BRANCH: ${{ github.branch }}
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Run the tests
        run: echo "testing $BRANCH"
        run: uv run pytest
~~~~

**Solution.** pull_request, runs-on, needs: lint, github.head_ref, one run block.

file: `solutions/stage4/fix_workflow.yml`

~~~~yml
name: CI
on:
  pull_request:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .

  test:
    needs: lint
    runs-on: ubuntu-latest
    env:
      BRANCH: ${{ github.head_ref }}
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Run the tests
        run: |
          echo "testing $BRANCH"
          uv run pytest
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- starts on a pull request: event `pull_request`, branch `main`: the workflow starts
- test waits for lint: `jobs.test.needs` is one of `['lint', ['lint']]`
- both jobs do their work: offline run, event `pull_request`, ref `refs/pull/7/merge`: `lint` success, `test` success; log of `lint` matches `All checks passed`; log of `test` matches `(?s)testing (feature|7/merge|refs/pull/7/merge)\s.*2 passed`
- broken test is red: offline run, event `pull_request` on a fresh repo with `bad_test`: `test` failure

**The untouched scaffold fails because:** actionlint reports the mistakes, starting with the unknown event `pull_requests`. The duplicate `run` key comes last.

**Hints.**

file: `hints/stage4/fix_workflow.md`

~~~~markdown
## Hint 1

The first messages are about names: an event, a key of the job, and a job that does not exist. Compare each with the lesson.

## Hint 2

`github` has no property `branch`. In a pull request, the name of the branch is `github.head_ref`. A step can have only one `run`: put two commands in one block with `|`.

## Hint 3

Fix these five: `pull_request:`, `runs-on:`, `needs: lint`, `${{ github.head_ref }}`, and

```yaml
        run: |
          echo "testing $BRANCH"
          uv run pytest
```
~~~~

### 4.6 `honest_failures` — Read a red run, and keep red runs red (lesson)

**Goal.** The learner can find the failing step in a log and can spot the settings that hide a failure.

**Page.** `lessons/stage4/honest_failures.md`

**Sections.**

1. Read a log from the bottom: exit code, command, output
2. A step fails when its command ends with anything but 0. Later steps are skipped
3. `|| true` and `continue-on-error: true` turn red into green
4. Pipes: `pytest | tee report.txt` returns the exit code of `tee`. GitHub's default is `bash -e`; writing `shell: bash` gives `bash -eo pipefail`
5. `if: always()` runs a step even after a failure: right for uploading a report, wrong for a deploy

**Diagram.** Two pipes side by side: `pytest` (exit 1) into `tee` (exit 0). Without pipefail the step reports 0. With pipefail it reports 1.

**Worked example.** The same failing test under three settings (plain, `| tee`, `| tee` with `shell: bash`), with the exit code of each step.

### 4.7 `honest_checks` — Find the checks that cannot fail (exercise)

**Goal.** Remove three ways of hiding failures while keeping the test report.

**Lesson page.** `honest_failures`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage4/honest_checks.yml`

~~~~yml
# Exercise: Find the checks that cannot fail
#
# Goal: this workflow is always green, even when the code is broken. Make it honest.
#
# Each of the three checks hides its failure in a different way. Fix all three.
# Keep the test report: the file test-report.txt must still be written, and it
# must be uploaded when the tests fail too. That is when somebody reads it.
#
# Try it:
#     uv run cicd-lab honest_checks --variant bad_test
#     cd playground/honest_checks && (pytest | tee test-report.txt); echo $?
# Check it: press v in cicd-learn.

name: CI
on: pull_request

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check . || true
      - run: uv run ruff format --check .
        continue-on-error: true

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Run the tests
        run: uv run pytest | tee test-report.txt
      - uses: actions/upload-artifact@v7
        with:
          name: test-report
          path: test-report.txt
~~~~

**Solution.** Drop `|| true` and continue-on-error, add `shell: bash`, add `if: always()` to the upload.

file: `solutions/stage4/honest_checks.yml`

~~~~yml
name: CI
on: pull_request

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Run the tests
        shell: bash
        run: uv run pytest | tee test-report.txt
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: test-report
          path: test-report.txt
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- clean repo is green: offline run, event `pull_request`: `lint` success, `test` success; `test` uploads `test-report`
- lint problem is red: offline run, event `pull_request` on a fresh repo with `bad_python`: `lint` failure
- format problem is red: offline run, event `pull_request` on a fresh repo with `bad_format`: `lint` failure
- broken test is red, with a report: offline run, event `pull_request` on a fresh repo with `bad_test`: `test` failure; `test` uploads `test-report`

**The untouched scaffold fails because:** All three broken variants end green.

**Hints.**

file: `hints/stage4/honest_checks.md`

~~~~markdown
## Hint 1

Look for what each check does with a failure. One replaces it, one ignores it, one loses it in a pipe.

## Hint 2

`tee` always succeeds. Bash can be told to report the failure of any command in a pipe, and GitHub does that when you name the shell yourself.

## Hint 3

Remove `|| true` and `continue-on-error: true`. Add `shell: bash` to the test step (it turns on pipefail), and add `if: always()` to the upload step.
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- Workflow, event, job, step, action, runner: which contains which
- Each job starts on an empty machine, so checkout comes first
- `push` versus `pull_request`, and which branch `branches:` means for each
- `paths` filters, and why a skipped workflow blocks a required check forever
- `schedule` uses cron in UTC unless a timezone is given
- Three ways to hide a failure: `|| true`, `continue-on-error: true`, a pipe without pipefail
- `bash -e` (no `shell:`) versus `bash -eo pipefail` (`shell: bash`)
- What actionlint finds before you push


## Stage 5 — Jobs, caches, secrets and artifacts

2 lessons, 5 exercises. Quiz: `quiz/stage5.yaml`, attached to `pass_artifact`.

### 5.1 `jobs_and_matrix` — Many jobs, many versions (lesson)

**Goal.** The learner can split work into jobs, order them with `needs`, and run one job for several Python versions.

**Page.** `lessons/stage5/jobs_and_matrix.md`

**Sections.**

1. Why split: faster, and the name of the red job tells you what broke
2. `needs`: wait for these jobs, and skip if one of them fails
3. Every job starts on its own empty machine
4. `strategy.matrix`: one job, several runs. The check names become `test (3.12)`, `test (3.13)`
5. Quote versions: `3.10` without quotes is the number 3.1
6. `fail-fast: false`: let the other versions finish

**Diagram.** Three lanes starting together (lint, test 3.12, test 3.13) and a fourth box, warehouse, which starts when all of them are green.

**Worked example.** The one-job workflow of Stage 4 cut into three jobs, with the time of each before and after.

### 5.2 `split_jobs` — Split one job into three (exercise)

**Goal.** Run independent checks in parallel and make an expensive job wait for the cheap ones.

**Lesson page.** `jobs_and_matrix`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage5/split_jobs.yml`

~~~~yml
# Exercise: Split one job into three
#
# Goal: replace the single job with three jobs named lint, test and warehouse.
#
#   lint       ruff check and ruff format --check
#   test       pytest
#   warehouse  dbt build, in the folder warehouse/
#
# lint and test start at the same time. warehouse starts only when both are green.
# Remember that every job starts on an empty machine.
#
# Try it:
#     uv run cicd-lab split_jobs
#     cd playground/split_jobs && actionlint
# Check it: press v in cicd-learn.

name: CI
on: pull_request

jobs:
  everything:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run pytest
      - run: uv run dbt build
        working-directory: warehouse
~~~~

**Solution.** Three jobs, each with the setup steps, and `needs: [lint, test]` on warehouse.

file: `solutions/stage5/split_jobs.yml`

~~~~yml
name: CI
on: pull_request

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest

  warehouse:
    needs: [lint, test]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build
        working-directory: warehouse
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- all green: offline run, event `pull_request`: `lint` success, `test` success, `warehouse` success; log of `lint` matches `already formatted`; log of `test` matches `2 passed`; log of `warehouse` matches `Completed successfully`
- lint problem: test still runs, warehouse waits: offline run, event `pull_request` on a fresh repo with `bad_python`: `lint` failure, `test` success, `warehouse` skipped
- broken test: lint still runs, warehouse waits: offline run, event `pull_request` on a fresh repo with `bad_test`: `lint` success, `test` failure, `warehouse` skipped
- the old job is gone: `jobs.everything` is absent

**The untouched scaffold fails because:** The jobs lint, test and warehouse do not exist.

**Hints.**

file: `hints/stage5/split_jobs.md`

~~~~markdown
## Hint 1

Start by copying the job twice. Each copy keeps the first three steps (checkout, setup-uv, uv sync) and only its own checks.

## Hint 2

A job waits for others with `needs`. It takes one name or a list.

## Hint 3

Under `warehouse:` write `needs: [lint, test]`. Do not put `needs` on `lint` or `test`. The warehouse job ends with:

```yaml
      - run: uv run dbt build
        working-directory: warehouse
```
~~~~

### 5.3 `python_matrix` — Test on several Python versions (exercise)

**Goal.** Run one job once per Python version with a matrix.

**Lesson page.** `jobs_and_matrix`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage5/python_matrix.yml`

~~~~yml
# Exercise: Test on several Python versions
#
# Goal: run the tests on Python 3.12, 3.13 and 3.14 with one job.
#
#   1. Add a matrix with the key `python-version` and the three versions, as text.
#   2. If one version fails, the others must still finish.
#   3. Give the version to setup-uv. Its input is called `python-version`.
#
# Try it:
#     uv run cicd-lab python_matrix
#     cd playground/python_matrix && actionlint
# Check it: press v in cicd-learn.

name: CI
on: pull_request

jobs:
  test:
    runs-on: ubuntu-latest
    # TODO: the matrix
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest
~~~~

**Solution.** strategy.matrix, fail-fast: false, with.python-version.

file: `solutions/stage5/python_matrix.yml`

~~~~yml
name: CI
on: pull_request

jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13", "3.14"]
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          python-version: ${{ matrix.python-version }}
      - run: uv sync --locked
      - run: uv run pytest
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- three versions, as text: `jobs.test.strategy.matrix.python-version` equals `['3.12', '3.13', '3.14']`
- others keep running: `jobs.test.strategy.fail-fast` equals `False`
- setup-uv gets the version: job `test` has a step for `astral-sh/setup-uv` whose `with.python-version` matches `^\$\{\{\s*matrix\.python-version\s*\}\}$`
- the job runs: offline run, event `pull_request`: `test` success; log of `test` matches `(?s)(2 passed.*){3}`

**The untouched scaffold fails because:** There is no matrix.

**Hints.**

file: `hints/stage5/python_matrix.md`

~~~~markdown
## Hint 1

The matrix goes under `strategy:`, at the same level as `runs-on` and `steps`.

## Hint 2

Inside the job, the current version is `${{ matrix.python-version }}`. Pass it with a `with:` block under setup-uv. The setting that stops the other runs is `fail-fast`, and it is on by default.

## Hint 3

```yaml
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13", "3.14"]
```

```yaml
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          python-version: ${{ matrix.python-version }}
```
~~~~

### 5.4 `cache_secrets_artifacts` — Caches, secrets and artifacts (lesson)

**Goal.** The learner can choose between a cache and an artifact, and can give one step a secret without leaking it.

**Page.** `lessons/stage5/cache_secrets_artifacts.md`

**Sections.**

1. Cache: files you could download again. Artifact: files the run produced
2. Cache keys: `runner.os` plus `hashFiles(...)` of the file that decides the content. A changed file gives a new key
3. setup-uv already caches uv's downloads on GitHub's runners. You add caches for other tools, such as pre-commit's hook environments in `~/.cache/pre-commit`
4. Artifacts: `upload-artifact` in one job, `needs` plus `download-artifact` in the next. `if-no-files-found: error` stops you from uploading nothing
5. Secrets: saved in the repo settings, read as `${{ secrets.NAME }}`, passed through `env:` on the one step that needs it. GitHub replaces the value with *** in logs
6. A pull request from a fork gets no secrets
7. `permissions: contents: read` at the top: every permission you leave out becomes none
8. Pin third-party actions to a full commit SHA when the workflow handles secrets

**Diagram.** Two shelves: the cache shelf (labelled with a key, may be empty tomorrow) and the artifact shelf (labelled with the run number). A locked box beside them holds the secrets, with one wire to one step.

**Worked example.** The key `pre-commit-Linux-4f1c…` before and after a line in `.pre-commit-config.yaml` changes.

### 5.5 `cache_hooks` — Cache the pre-commit hooks (exercise)

**Goal.** Write a cache step whose key changes exactly when the cached content must change.

**Lesson page.** `cache_secrets_artifacts`. **Learner's file goes to** `.github/workflows/hooks.yml` in the practice repo. **Variants under it:** `local_hooks`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage5/cache_hooks.yml`

~~~~yml
# Exercise: Cache the pre-commit hooks
#
# Goal: keep pre-commit's hook environments between runs.
#
# Add an actions/cache@v6 step before the step that runs the hooks:
#   1. cache the folder ~/.cache/pre-commit
#   2. build the key from three parts joined with dashes: the word pre-commit,
#      the runner's operating system, and the hash of .pre-commit-config.yaml
#   3. if there is no exact match, start from the newest cache for the same
#      operating system (use restore-keys)
#
# Try it:
#     uv run cicd-lab cache_hooks
#     cd playground/cache_hooks && actionlint
# Check it: press v in cicd-learn.

name: Hooks
on: pull_request

jobs:
  hooks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      # TODO: the cache
      - run: uv run pre-commit run --all-files
~~~~

**Solution.** The cache step from hint 3, before the pre-commit step.

file: `solutions/stage5/cache_hooks.yml`

~~~~yml
name: Hooks
on: pull_request

jobs:
  hooks:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - uses: actions/cache@v6
        with:
          path: ~/.cache/pre-commit
          key: pre-commit-${{ runner.os }}-${{ hashFiles('.pre-commit-config.yaml') }}
          restore-keys: pre-commit-${{ runner.os }}-
      - run: uv run pre-commit run --all-files
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- cache path: job `hooks` has a step for `actions/cache` whose `with.path` matches `^~/\.cache/pre-commit/?$`
- cache key: job `hooks` has a step for `actions/cache` whose `with.key` matches `^pre-commit-\$\{\{\s*runner\.os\s*\}\}-\$\{\{\s*hashFiles\(\s*'(\*\*/)?\.pre-commit-config\.yaml'\s*\)\s*\}\}$`
- fallback key: job `hooks` has a step for `actions/cache` whose `with.restore-keys` matches `^pre-commit-\$\{\{\s*runner\.os\s*\}\}-$`
- cache comes first: job `hooks` has a step for `pre-commit run`, placed after `actions/cache`
- hooks still run: offline run, event `pull_request`: `hooks` success; log of `hooks` matches `ruff check.*Passed`

**The untouched scaffold fails because:** There is no cache step.

**Hints.**

file: `hints/stage5/cache_hooks.md`

~~~~markdown
## Hint 1

The step has a `with:` block with `path`, `key` and `restore-keys`.

## Hint 2

The operating system is `${{ runner.os }}`. The hash of a file is `${{ hashFiles('name') }}`, with single quotes. A restore key is the beginning of the real key.

## Hint 3

```yaml
      - uses: actions/cache@v6
        with:
          path: ~/.cache/pre-commit
          key: pre-commit-${{ runner.os }}-${{ hashFiles('.pre-commit-config.yaml') }}
          restore-keys: pre-commit-${{ runner.os }}-
```
~~~~

### 5.6 `secret_step` — Give a secret to one step (exercise)

**Goal.** Replace a token in the file with a repository secret, scoped to one step, and limit the workflow's permissions.

**Lesson page.** `cache_secrets_artifacts`. **Learner's file goes to** `.github/workflows/api.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage5/secret_step.yml`

~~~~yml
# Exercise: Give a secret to one step
#
# Goal: somebody pasted a token into this workflow. Clean it up.
#
#   1. Remove the token. Read it from the secret BOOKING_API_TOKEN.
#   2. Only the step that calls scripts/check_api.py may see it, through its env.
#   3. Pull requests from forks get no secrets, so that step must run on pushes
#      only. The tests still run for both events.
#   4. The workflow only needs to read the code. Say so with `permissions` at
#      the top of the workflow.
#
# In real life you would also cancel the old token: it stays in the git history.
#
# Try it:
#     uv run cicd-lab secret_step
#     cd playground/secret_step && actionlint
# Check it: press v in cicd-learn.

name: API
on: [push, pull_request]

env:
  BOOKING_API_TOKEN: stays_live_7f3a9c

jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest
      - name: Check the API token
        run: uv run python scripts/check_api.py
~~~~

**Solution.** Step-level env from secrets, `if: github.event_name == 'push'`, `permissions: contents: read`.

file: `solutions/stage5/secret_step.yml`

~~~~yml
name: API
on: [push, pull_request]

permissions:
  contents: read

jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest
      - name: Check the API token
        if: github.event_name == 'push'
        env:
          BOOKING_API_TOKEN: ${{ secrets.BOOKING_API_TOKEN }}
        run: uv run python scripts/check_api.py
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- token is gone: `stays_live` is nowhere in the file, comments included
- one step has the secret: `secrets.BOOKING_API_TOKEN` appears once (comments removed)
- not for the whole workflow: `env.BOOKING_API_TOKEN` is absent
- not for the whole job: `jobs.api.env.BOOKING_API_TOKEN` is absent
- secret on the step: job `api` has a step for `check_api` whose `env.BOOKING_API_TOKEN` matches `^\$\{\{\s*secrets\.BOOKING_API_TOKEN\s*\}\}$`
- read-only: `permissions` is one of `[{'contents': 'read'}, 'read-all']`
- push uses the secret: offline run, event `push`: `api` success; log of `api` matches `token found, 16 characters`
- pull request skips it: offline run, event `pull_request`: `api` success; log of `api` matches `2 passed`; log of `api` does not match `BOOKING_API_TOKEN is empty|token found`

**The untouched scaffold fails because:** The token is in the file, and there is no permissions block.

**Hints.**

file: `hints/stage5/secret_step.md`

~~~~markdown
## Hint 1

Three blocks change: the `env:` at the top goes away, `permissions:` takes its place, and the last step gains two keys.

## Hint 2

A step can have its own `env:` and its own `if:`. The name of the event is `github.event_name`.

## Hint 3

```yaml
permissions:
  contents: read
```

```yaml
      - name: Check the API token
        if: github.event_name == 'push'
        env:
          BOOKING_API_TOKEN: ${{ secrets.BOOKING_API_TOKEN }}
        run: uv run python scripts/check_api.py
```
~~~~

### 5.7 `pass_artifact` — Pass a file between jobs (exercise)

**Goal.** Move a built DuckDB file from one job to the next with an artifact.

**Lesson page.** `cache_secrets_artifacts`. **Learner's file goes to** `.github/workflows/report.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage5/pass_artifact.yml`

~~~~yml
# Exercise: Pass a file between jobs
#
# Goal: `build` makes a warehouse file, and `report` prints revenue per city from it.
#
# Right now `report` fails: it starts on an empty machine, so the file is missing.
#
#   1. In `build`, upload warehouse/stays.duckdb as an artifact named `warehouse`.
#      If the file does not exist, the step must fail.
#   2. In `report`, wait for `build` and download the artifact into the folder
#      warehouse, so that the last step finds the file.
#
# Try it:
#     uv run cicd-lab pass_artifact
#     cd playground/pass_artifact && actionlint
# Check it: press v in cicd-learn.

name: Report
on: workflow_dispatch

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build --target prod
        working-directory: warehouse
      # TODO: upload the file

  report:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      # TODO: download the file
      - run: uv run python scripts/report.py warehouse/stays.duckdb prod
~~~~

**Solution.** upload-artifact in build, needs plus download-artifact in report.

file: `solutions/stage5/pass_artifact.yml`

~~~~yml
name: Report
on: workflow_dispatch

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build --target prod
        working-directory: warehouse
      - uses: actions/upload-artifact@v7
        with:
          name: warehouse
          path: warehouse/stays.duckdb
          if-no-files-found: error

  report:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - uses: actions/download-artifact@v8
        with:
          name: warehouse
          path: warehouse
      - run: uv run python scripts/report.py warehouse/stays.duckdb prod
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- missing file is an error: job `build` has a step for `actions/upload-artifact` whose `with.if-no-files-found` matches `^error$`
- report reads the file: offline run, event `workflow_dispatch`: `build` success, `report` success; log of `report` matches `Hanoi: \d+`; `build` uploads `warehouse`
- no report from a failed build: offline run, event `workflow_dispatch` on a fresh repo with `bad_city`: `build` failure, `report` skipped

**The untouched scaffold fails because:** Nothing is uploaded, and report finds no file.

**Hints.**

file: `hints/stage5/pass_artifact.md`

~~~~markdown
## Hint 1

The two actions are `actions/upload-artifact@v7` and `actions/download-artifact@v8`. The name must be the same in both.

## Hint 2

An artifact with one file holds only that file, without its folder. So the download needs `path: warehouse` to put it back where the script looks.

## Hint 3

In `build`:

```yaml
      - uses: actions/upload-artifact@v7
        with:
          name: warehouse
          path: warehouse/stays.duckdb
          if-no-files-found: error
```

In `report`, add `needs: build` and:

```yaml
      - uses: actions/download-artifact@v8
        with:
          name: warehouse
          path: warehouse
```
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- Jobs run at the same time unless `needs` orders them
- Jobs do not share files: use artifacts, or outputs for small values
- What a matrix is, why versions need quotes, and what `fail-fast: false` does
- A cache is a speed-up you can lose; an artifact is a result you want to keep
- What belongs in a cache key, and what `restore-keys` is for
- Secrets: where they live, how a step gets one, and why pull requests from forks do not get them
- `permissions`: anything you do not list becomes none


## Stage 6 — Run workflows with act

1 lessons, 3 exercises. Quiz: `quiz/stage6.yaml`, attached to `act_outputs`.

### 6.1 `run_with_act` — A real run on your own computer (lesson)

**Goal.** The learner can install act, build the course's runner image, and run a workflow in Docker.

**Page.** `lessons/stage6/run_with_act.md`

**Sections.**

1. Why run locally: no push, no waiting, no history full of `fix ci` commits
2. Install act 0.2.99. Mac: `brew install act`. WSL: download the release file and put `act` in `/usr/local/bin`
3. Build the runner image once: `docker build -t cicd-runner:1 docker/runner` (about 1 GB on disk)
4. `act -l` lists the jobs. `act push` or `act pull_request` runs them. `-W` picks a file, `-j` picks a job
5. The repo's `.actrc`: the image, no pull, no network, and a local stand-in for setup-uv. act ignores some of these lines in a project file unless you add `--trust-project-actrc`. Add it only for a repo you trust
6. Read act's output: `⭐ Run`, `✅ Success`, `❌ Failure`, `🏁 Job failed`
7. act copies the folder you are in, uncommitted changes included. It is a copy of GitHub Actions, not the real thing

**Diagram.** Your laptop, with act in the middle. It reads `ci.yml` on the left and starts one container per job on the right. The network cable to GitHub is unplugged.

**Worked example.** `act push --trust-project-actrc` on a two-job workflow, first with a failing test, then fixed. Show the ❌ line and the exit code.

### 6.2 `act_first_run` — Green in the linter, red in a run (exercise)

**Goal.** Use act to find two problems that actionlint cannot see.

**Lesson page.** `run_with_act`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.  **Needs Docker and act.**

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage6/act_first_run.yml`

~~~~yml
# Exercise: Green in the linter, red in a run
#
# Goal: make this workflow pass in a real run.
#
# actionlint finds nothing wrong here, but the workflow fails when it runs.
# There are two problems. Run it with act, read the first ❌ line and the lines
# above it, fix the cause, and run it again. dbt looks for dbt_project.yml and
# profiles.yml in the folder where it runs.
#
# You need Docker running, act installed and the image built. The lesson
# "A real run on your own computer" shows how. No Docker? Press s to skip.
#
# Try it:
#     uv run cicd-lab act_first_run
#     cd playground/act_first_run && act push --trust-project-actrc
# Check it: press v in cicd-learn.

name: CI
on: push

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest

  warehouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build
~~~~

**Solution.** Add checkout to test and working-directory to warehouse.

file: `solutions/stage6/act_first_run.yml`

~~~~yml
name: CI
on: push

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest

  warehouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build
        working-directory: warehouse
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- tests pass in act: `act push` for job `test` ends in success, log matches `2 passed`
- warehouse builds in act: `act push` for job `warehouse` ends in success, log matches `Completed successfully`

**The untouched scaffold fails because:** `uv sync` finds no project in test, and in `warehouse`, dbt stops because the path `/root/.dbt` does not exist.

**Hints.**

file: `hints/stage6/act_first_run.md`

~~~~markdown
## Hint 1

Run one job at a time with `-j test` and `-j warehouse`. What files does the first job have when `uv sync` starts?

## Hint 2

The job `test` never copies the repo onto the runner. The job `warehouse` runs dbt at the top of the repo, but `dbt_project.yml` and `profiles.yml` are in a folder, so dbt cannot find them.

## Hint 3

Add `- uses: actions/checkout@v7` as the first step of `test`, and `working-directory: warehouse` under the dbt step.
~~~~

### 6.3 `act_event_secret` — Choose the event and pass a secret (exercise)

**Goal.** Write an act command that picks an event, a file, a job and a secret.

**Lesson page.** `run_with_act`. **Learner's file goes to** `run_act.sh` in the practice repo. **Variants under it:** `api_workflow`.  **Needs Docker and act.**

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage6/act_event_secret.sh`

~~~~sh
# Exercise: Choose the event and pass a secret
#
# Goal: run one job of .github/workflows/api.yml with act, the way a push would.
#
# Complete the last line so that act:
#   1. runs the push event (the workflow also listens to pull_request)
#   2. uses only the file .github/workflows/api.yml
#   3. runs only the job `api`
#   4. passes the secret BOOKING_API_TOKEN. The value is already in an
#      environment variable. Give act the name only, so that the value does not
#      end up in your shell history.
#
# Keep --trust-project-actrc: it lets act read this repo's .actrc.
# No Docker? Press s to skip.
#
# Try it:
#     uv run cicd-lab act_event_secret
#     cd playground/act_event_secret && bash run_act.sh
# Check it: press v in cicd-learn.

set -e
export BOOKING_API_TOKEN="practice-token-123"

act pull_request --trust-project-actrc
~~~~

**Solution.** The one command in hint 3.

file: `solutions/stage6/act_event_secret.sh`

~~~~sh
set -e
export BOOKING_API_TOKEN="practice-token-123"

act push --trust-project-actrc -W .github/workflows/api.yml -j api -s BOOKING_API_TOKEN
~~~~

**Passes when all of these hold.**

- only the name of the secret: the file (comments removed) does not match `(-s|--secret)[ =]*["']?BOOKING_API_TOKEN=`
- only api.yml: the file (comments removed) matches `(-W|--workflows)[ =]\S*api\.yml`
- act runs the job: `bash run_act.sh` exits 0, output matches `token found, 18 characters` (needs Docker and act)
- only that job runs: `bash run_act.sh` exits 0, output matches `\A(?!(?s:.*)slow job ran)` (needs Docker and act)

**The untouched scaffold fails because:** With pull_request the token step is skipped, and the job `slow` runs as well.

**Hints.**

file: `hints/stage6/act_event_secret.md`

~~~~markdown
## Hint 1

The first word after `act` is the event. The three options are `-W`, `-j` and `-s`.

## Hint 2

`-W` takes the path of a workflow file. `-j` takes a job id. `-s NAME` reads the value from the environment variable with that name.

## Hint 3

`act push --trust-project-actrc -W .github/workflows/api.yml -j api -s BOOKING_API_TOKEN`
~~~~

### 6.4 `act_outputs` — Pass a value between jobs (exercise)

**Goal.** Replace a shared file that cannot work with a job output.

**Lesson page.** `run_with_act`. **Learner's file goes to** `.github/workflows/count.yml` in the practice repo.  **Needs Docker and act.**

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage6/act_outputs.yml`

~~~~yml
# Exercise: Pass a value between jobs
#
# Goal: `count` counts the bookings, and `publish` prints the number.
#
# It does not work: the file rows.txt exists only on the machine of the first job.
# For one small value an output is simpler than an artifact.
#
#   1. In `count`, write rows=<number> to the file $GITHUB_OUTPUT.
#      Give the step an id, and declare `rows` in the job's `outputs`.
#   2. In `publish`, wait for `count` and print: 400 bookings
#      Read the number from the output, through an env variable.
#
# No Docker? Press s to skip.
#
# Try it:
#     uv run cicd-lab act_outputs
#     cd playground/act_outputs && act push --trust-project-actrc
# Check it: press v in cicd-learn.

name: Count
on: push

jobs:
  count:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - run: tail -n +2 warehouse/seeds/raw_bookings.csv | wc -l | tr -d ' ' > rows.txt

  publish:
    runs-on: ubuntu-latest
    steps:
      - run: echo "$(cat rows.txt) bookings"
~~~~

**Solution.** Step id and $GITHUB_OUTPUT, job outputs, needs, env.

file: `solutions/stage6/act_outputs.yml`

~~~~yml
name: Count
on: push

jobs:
  count:
    runs-on: ubuntu-latest
    outputs:
      rows: ${{ steps.count.outputs.rows }}
    steps:
      - uses: actions/checkout@v7
      - id: count
        run: |
          rows=$(tail -n +2 warehouse/seeds/raw_bookings.csv | wc -l | tr -d ' ')
          echo "rows=$rows" >> "$GITHUB_OUTPUT"

  publish:
    needs: count
    runs-on: ubuntu-latest
    steps:
      - env:
          ROWS: ${{ needs.count.outputs.rows }}
        run: echo "$ROWS bookings"
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- count declares the output: `jobs.count.outputs.rows` matches the regex `steps\.[\w-]+\.outputs\.rows`
- publish waits for count: `jobs.publish.needs` is one of `['count', ['count']]`
- publish prints the number: `act push` ends in success, log matches `\| 400 bookings`
- the number is counted, not typed: the same on a fresh repo with `duplicate_booking`, log matches `\| 401 bookings`

**The untouched scaffold fails because:** `rows.txt` does not exist in the second container, so the line has no number.

**Hints.**

file: `hints/stage6/act_outputs.md`

~~~~markdown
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
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- act runs a workflow in Docker containers on your computer
- What `act -l` and `act <event>` do
- Which image stands in for `ubuntu-latest`, and why the course builds its own
- How to pass a secret with `-s NAME` without writing the value on the command line
- What act does not check: branch rules, environments, GitHub's own runner image
- Why jobs cannot see each other's files, and how outputs pass a small value


## Stage 7 — dbt in CI

2 lessons, 5 exercises. Quiz: `quiz/stage7.yaml`, attached to `slim_job`.

### 7.1 `dbt_build_in_ci` — dbt build as a check (lesson)

**Goal.** The learner can explain what `dbt build` proves in CI and can set up a separate CI target.

**Page.** `lessons/stage7/dbt_build_in_ci.md`

**Sections.**

1. dbt in five minutes: models are select statements, `ref` links them, tests are queries that must return no rows
2. `dbt build`: seeds, models and tests in order. A failed test skips everything after it
3. Exit codes: 0 all good, 1 something failed, 2 dbt was called the wrong way or crashed
4. DuckDB as a CI warehouse: one file, no account, gone after the job
5. Targets: dev, ci, prod. A schema per pull request with `env_var('DBT_SCHEMA', 'ci')`
6. Keep `target/run_results.json` as an artifact, also when the build fails

**Diagram.** The graph raw_listings → stg_listings → fct_bookings → city_revenue. A failing test on stg_listings paints everything to its right grey (SKIP).

**Worked example.** Listing 7 with the city `Sapa Town`: the accepted_values test on stg_listings fails, `Done. PASS=… ERROR=1 SKIP=…`, exit code 1.

### 7.2 `ci_target` — Add a CI target (exercise)

**Goal.** Add a dbt target whose schema and database file come from environment variables.

**Lesson page.** `dbt_build_in_ci`. **Learner's file goes to** `warehouse/profiles.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage7/ci_target.yml`

~~~~yml
# Exercise: Add a CI target
#
# Goal: give CI its own target, so a pull request never writes to dev or prod.
#
# Add an output named `ci`:
#   1. DuckDB, 4 threads, the same `path` line as the other outputs
#   2. the schema comes from the environment variable DBT_SCHEMA. When it is not
#      set, use the schema `ci`
#
# `dev` stays the default target.
#
# Try it:
#     uv run cicd-lab ci_target
#     cd playground/ci_target/warehouse && DBT_SCHEMA=pr_12 dbt build --target ci
# Check it: press v in cicd-learn.

stays:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: dev
      threads: 4
    # TODO: ci
    prod:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: prod
      threads: 4
~~~~

**Solution.** The ci output from hint 3.

file: `solutions/stage7/ci_target.yml`

~~~~yml
stays:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: dev
      threads: 4
    ci:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'ci') }}"
      threads: 4
    prod:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: prod
      threads: 4
~~~~

**Passes when all of these hold.**

- build with the default schema: `cd warehouse && dbt build --target ci --quiet` exits 0
- build with a schema per pull request: `cd warehouse && DBT_SCHEMA=pr_12 dbt build --target ci --quiet` exits 0
- tables are in ci and pr_12: `select distinct table_schema from information_schema.tables order by 1` on `warehouse/stays.duckdb` returns `[['ci'], ['pr_12']]`
- the database file can be moved: `cd warehouse && STAYS_DB=other.duckdb dbt build --target ci --quiet && test -f other.duckdb` exits 0
- dev is still the default: `stays.target` equals `dev`
- four threads: `stays.outputs.ci.threads` equals `4`

**The untouched scaffold fails because:** dbt stops: the profile has no target named ci.

**Hints.**

file: `hints/stage7/ci_target.md`

~~~~markdown
## Hint 1

Copy the `prod` block, change its name, and look at how its `path` reads an environment variable.

## Hint 2

`env_var` takes the name of the variable and a default value. Because the line starts with `{{`, YAML needs double quotes around it.

## Hint 3

```yaml
    ci:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'ci') }}"
      threads: 4
```
~~~~

### 7.3 `data_tests` — Tests that guard the data (exercise)

**Goal.** Add data tests that stop a build when a booking is duplicated or points to a missing listing.

**Lesson page.** `dbt_build_in_ci`. **Learner's file goes to** `warehouse/models/marts/marts.yml` in the practice repo. **Variants under it:** `bare_staging`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage7/data_tests.yml`

~~~~yml
# Exercise: Tests that guard the data
#
# Goal: make `dbt build` fail when the bookings data is broken.
#
# Two bad files reached the team last month:
#   - booking 44 appeared twice, so its revenue counted double
#   - booking 44 pointed to listing 99, which does not exist
#
# Add tests to stop both. Think about where each problem is still visible:
# fct_bookings joins to listings, so a booking without a listing disappears there.
# That is why this file also describes stg_bookings.
#
# Try it:
#     uv run cicd-lab data_tests --variant orphan_booking
#     cd playground/data_tests/warehouse && dbt build
# Check it: press v in cicd-learn.

models:
  - name: stg_bookings
    columns:
      - name: listing_id
        # TODO: every listing_id must exist in stg_listings

  - name: fct_bookings
    columns:
      - name: booking_id
        # TODO: no booking twice, and none without an id
~~~~

**Solution.** relationships on stg_bookings.listing_id; unique and not_null on fct_bookings.booking_id.

file: `solutions/stage7/data_tests.yml`

~~~~yml
models:
  - name: stg_bookings
    columns:
      - name: listing_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_listings')
                field: listing_id

  - name: fct_bookings
    columns:
      - name: booking_id
        data_tests: [unique, not_null]
~~~~

**Passes when all of these hold.**

- good data passes: `cd warehouse && dbt build` exits 0, output matches `Done\. PASS=1[1-9] `
- duplicate booking fails: `cd warehouse && dbt build` on a fresh repo with `duplicate_booking` exits 1, output matches `in test unique`
- missing listing fails: `cd warehouse && dbt build` on a fresh repo with `orphan_booking` exits 1, output matches `in test relationships`
- not_null is there: `cd warehouse && dbt ls --resource-type test` exits 0, output matches `not_null_fct_bookings_booking_id`

**The untouched scaffold fails because:** Without tests both broken files build without an error.

**Hints.**

file: `hints/stage7/data_tests.md`

~~~~markdown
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
~~~~

### 7.4 `dbt_job` — Build the warehouse in CI (exercise)

**Goal.** Write a job that lints the models, builds them in the CI target and keeps the results.

**Lesson page.** `dbt_build_in_ci`. **Learner's file goes to** `.github/workflows/warehouse.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage7/dbt_job.yml`

~~~~yml
# Exercise: Build the warehouse in CI
#
# Goal: check the warehouse on every pull request.
#
# Complete the job `warehouse`. After the install step:
#   1. lint the models with sqlfluff (they are in warehouse/models)
#   2. run dbt build with the target ci, in the folder warehouse
#   3. set DBT_SCHEMA for that step to pr_ and the number of the pull request
#      (${{ github.event.number }})
#   4. upload warehouse/target/run_results.json as an artifact named
#      run-results, also when the build failed
#
# Try it:
#     uv run cicd-lab dbt_job
#     cd playground/dbt_job && actionlint
# Check it: press v in cicd-learn.

name: Warehouse
on: pull_request

jobs:
  warehouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      # TODO: lint, build, upload
~~~~

**Solution.** sqlfluff, dbt build with DBT_SCHEMA, upload with always().

file: `solutions/stage7/dbt_job.yml`

~~~~yml
name: Warehouse
on: pull_request

jobs:
  warehouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run sqlfluff lint warehouse/models
      - name: Build and test the models
        working-directory: warehouse
        env:
          DBT_SCHEMA: pr_${{ github.event.number }}
        run: uv run dbt build --target ci
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: run-results
          path: warehouse/target/run_results.json
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- clean repo is green: offline run, event `pull_request`: `warehouse` success; log of `warehouse` matches `pr_7\.city_revenue`; `warehouse` uploads `run-results`
- SQL lint problem is red: offline run, event `pull_request` on a fresh repo with `bad_sql`: `warehouse` failure; log of `warehouse` matches `CP01`
- bad data is red, with results: offline run, event `pull_request` on a fresh repo with `bad_city`: `warehouse` failure; log of `warehouse` matches `in test accepted_values`; `warehouse` uploads `run-results`

**The untouched scaffold fails because:** The job installs the tools and checks nothing.

**Hints.**

file: `hints/stage7/dbt_job.md`

~~~~markdown
## Hint 1

Two `run` steps and one `uses` step. Only the dbt step needs a working directory.

## Hint 2

The path of the artifact starts at the top of the repo, not in the working directory of another step. To run a step after a failure, use `if: always()`.

## Hint 3

```yaml
      - run: uv run sqlfluff lint warehouse/models
      - working-directory: warehouse
        env:
          DBT_SCHEMA: pr_${{ github.event.number }}
        run: uv run dbt build --target ci
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: run-results
          path: warehouse/target/run_results.json
```
~~~~

### 7.5 `slim_ci` — Build only what changed (lesson)

**Goal.** The learner can use a saved manifest to build only changed models and read the rest from production.

**Page.** `lessons/stage7/slim_ci.md`

**Sections.**

1. The problem: 300 models, one changed line, 40 minutes
2. `target/manifest.json` describes every model of a run. Save the one from production
3. `--select state:modified+ --state <folder>`: compare with the saved manifest, take what changed and everything after it
4. `--defer`: a `ref` to a model you did not build points to the production table
5. `dbt ls` with the same options shows the list without building
6. In this course ci and prod are two schemas in one DuckDB file, because deferred tables must be readable from the CI connection. In a cloud warehouse they are two schemas or databases in one account
7. What it misses: new data in the warehouse (an edited seed CSV is detected). Run the full build on a schedule

**Diagram.** The model graph with city_revenue circled (changed). Only city_revenue is built in ci, and one dashed arrow from ci.city_revenue back to prod.fct_bookings, labelled `--defer`.

**Worked example.** Add one column to city_revenue. `dbt ls --select state:modified+ --state ../prod-state` prints one model and its two tests, instead of 21 nodes.

### 7.6 `slim_commands` — Build one changed model (exercise)

**Goal.** Save production state, then build only a changed model and its tests against production tables.

**Lesson page.** `slim_ci`. **Learner's file goes to** `slim_ci.sh` in the practice repo. **Variants under it:** `change_kit`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage7/slim_commands.sh`

~~~~sh
# Exercise: Build one changed model
#
# Goal: build only what changed, and read everything else from production.
#
# The script builds production first. Then it puts a changed city_revenue model
# in place, the way a pull request would. Fill in the two TODOs:
#   1. save the manifest of the production build in a folder named prod-state,
#      next to the warehouse folder. Do it before the model changes.
#   2. with the target ci, build the changed models and everything after them.
#      Read the models you do not build from production.
#
# Try it:
#     uv run cicd-lab slim_commands
#     cd playground/slim_commands && bash slim_ci.sh
# Check it: press v in cicd-learn.

set -e
cd warehouse
dbt build --target prod --quiet

# TODO 1: keep a copy of target/manifest.json in ../prod-state

cp ../change/city_revenue.sql models/marts/city_revenue.sql

# TODO 2: build only what changed, in the ci target
dbt build --target ci
~~~~

**Solution.** Copy the manifest, then `dbt build --target ci --select state:modified+ --defer --state ../prod-state`.

file: `solutions/stage7/slim_commands.sh`

~~~~sh
set -e
cd warehouse
dbt build --target prod --quiet

mkdir -p ../prod-state
cp target/manifest.json ../prod-state/

cp ../change/city_revenue.sql models/marts/city_revenue.sql

dbt build --target ci --select state:modified+ --defer --state ../prod-state
~~~~

**Passes when all of these hold.**

- script runs: `bash slim_ci.sh` exits 0, output matches `Done\. PASS=3 WARN=0 ERROR=0`
- manifest is saved: `test -f prod-state/manifest.json` exits 0
- ci holds only the changed model: `select table_name from information_schema.tables where table_schema = 'ci'` on `warehouse/stays.duckdb` returns `[['city_revenue']]`
- ci has the new column: `select count(paid_nights) from ci.city_revenue` on `warehouse/stays.duckdb` returns `[[4]]`
- prod is unchanged: `select count(*) from information_schema.columns where table_schema = 'prod' and column_name = 'paid_nights'` on `warehouse/stays.duckdb` returns `[[0]]`
- dbt picks the changed models: the file (comments removed) matches `state:modified[\w.]*\+`

**The untouched scaffold fails because:** The full build runs all 21 nodes, and no manifest is saved.

**Hints.**

file: `hints/stage7/slim_commands.md`

~~~~markdown
## Hint 1

The manifest is in `target/`. The next dbt command overwrites it, so copy it first.

## Hint 2

The selector is `state:modified+`. It needs `--state` with the folder that holds the old manifest. `--defer` makes `ref('fct_bookings')` point to production.

## Hint 3

```bash
mkdir -p ../prod-state
cp target/manifest.json ../prod-state/
```

```bash
dbt build --target ci --select state:modified+ --defer --state ../prod-state
```
~~~~

### 7.7 `slim_job` — Slim CI in a workflow (exercise)

**Goal.** Use the state of the last production deploy in a pull request job.

**Lesson page.** `slim_ci`. **Learner's file goes to** `.github/workflows/warehouse.yml` in the practice repo. **Variants under it:** `change_mart`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage7/slim_job.yml`

~~~~yml
# Exercise: Slim CI in a workflow
#
# Goal: build only the changed models in a pull request.
#
# The deploy workflow of this repo uploads an artifact named prod-state after
# every deploy. It holds manifest.json and stays.duckdb. The job below already
# finds the last good deploy and downloads that artifact into prod-state/.
#
#   1. Copy prod-state/stays.duckdb to warehouse/stays.duckdb, so that the
#      production tables are there to read.
#   2. Run dbt build in the folder warehouse, with the target ci, for the changed
#      models and everything after them. Defer the rest to production.
#   3. The gh commands read runs and artifacts. Give the workflow the
#      permissions contents: read and actions: read.
#
# Try it:
#     uv run cicd-lab slim_job
#     cd playground/slim_job && actionlint
# Check it: press v in cicd-learn.

name: Warehouse
on: pull_request

# TODO: permissions

jobs:
  warehouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Download the state of the last deploy
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          run_id=$(gh run list --workflow deploy.yml --branch main --status success --limit 1 --json databaseId --jq '.[0].databaseId')
          gh run download "$run_id" --name prod-state --dir prod-state
      # TODO: copy the database, build what changed
~~~~

**Solution.** permissions, cp, and the slim build command.

file: `solutions/stage7/slim_job.yml`

~~~~yml
name: Warehouse
on: pull_request

permissions:
  contents: read
  actions: read

jobs:
  warehouse:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Download the state of the last deploy
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          run_id=$(gh run list --workflow deploy.yml --branch main --status success --limit 1 --json databaseId --jq '.[0].databaseId')
          gh run download "$run_id" --name prod-state --dir prod-state
      - run: cp prod-state/stays.duckdb warehouse/stays.duckdb
      - name: Build what changed
        working-directory: warehouse
        run: uv run dbt build --target ci --select state:modified+ --defer --state ../prod-state
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- permissions: `permissions` equals `{'contents': 'read', 'actions': 'read'}`
- only the changed model is built: offline run, event `pull_request`: `warehouse` success; log of `warehouse` matches `(?s)ci\.city_revenue.*Done\. PASS=3 WARN=0 ERROR=0`; log of `warehouse` does not match `(ci|dev|prod)\.fct_bookings`; `fixtures/bin/gh` stands in for gh
- a broken change is red: offline run, event `pull_request` on a fresh repo with `break_mart`: `warehouse` failure; log of `warehouse` matches `in test unique_city_revenue_city`; `fixtures/bin/gh` stands in for gh
- dbt picks the changed models: the file (comments removed) matches `state:modified[\w.]*\+`

**The untouched scaffold fails because:** There are no permissions, and dbt never runs.

**Hints.**

file: `hints/stage7/slim_job.md`

~~~~markdown
## Hint 1

Two steps are missing: a `cp`, and the dbt command from the exercise before this one.

## Hint 2

The dbt step runs in `warehouse/`, so the state folder is one level up: `--state ../prod-state`.

## Hint 3

```yaml
permissions:
  contents: read
  actions: read
```

```yaml
      - run: cp prod-state/stays.duckdb warehouse/stays.duckdb
      - working-directory: warehouse
        run: uv run dbt build --target ci --select state:modified+ --defer --state ../prod-state
```
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- `dbt build` runs seeds, models and tests in dependency order; a failed test skips what is downstream
- Unit tests check code, data tests check rows
- Why CI has its own target and schema
- `env_var` with a default value in `profiles.yml`
- What `manifest.json` is, and what `--state` compares it with
- What `state:modified+` selects, and what the plus sign adds
- What `--defer` does with a model that was not built
- Why the saved manifest must come from production and not from the pull request


## Stage 8 — Branch rules and releases

2 lessons, 3 exercises. Quiz: `quiz/stage8.yaml`, attached to `release_workflow`.

### 8.1 `protect_main` — Make the checks count (lesson)

**Goal.** The learner can describe a ruleset that protects main and knows which check names to require.

**Page.** `lessons/stage8/protect_main.md`

**Sections.**

1. Without a rule, a red check is only advice
2. The rules that matter here: `pull_request`, `required_status_checks`, `non_fast_forward`, `deletion`
3. Check names: the job's `name`, or its id if it has no name. A matrix job gives `test (3.12)` and so on
4. Strict checks: the branch must include the latest main
5. Skipped is not the same as missing: a job skipped by `if:` reports success, a workflow skipped by a path filter never reports
6. One gate job: `ci-ok` needs all the others, runs `if: always()`, and fails unless each one succeeded. Require only that name
7. Where to set it: Settings → Rulesets. GitHub can import a ruleset from a JSON file. You will write the same keys in YAML

**Diagram.** main as a castle with four locks on the gate, one per rule. A pull request holds the keys: one approval, and the green check `ci-ok`.

**Worked example.** The ruleset of this lesson, side by side with the matching screen in GitHub's settings.

### 8.2 `main_ruleset` — Write the rules for main (exercise)

**Goal.** Describe a branch ruleset with a review, strict status checks, and no force pushes or deletion.

**Lesson page.** `protect_main`. **Learner's file goes to** `ruleset.yml` in the practice repo. **Variants under it:** `gated_ci`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage8/main_ruleset.yml`

~~~~yml
# Exercise: Write the rules for main
#
# Goal: describe the rules that protect the default branch.
#
# The keys are the ones GitHub uses for rulesets. GitHub reads JSON; here you
# write YAML, because YAML allows comments. Complete the file:
#   1. the rules are active, for the default branch (~DEFAULT_BRANCH)
#   2. nobody can delete the branch, and nobody can force-push to it
#   3. a pull request needs 1 approval. A new push removes old approvals.
#   4. the check `ci-ok` must be green, and the branch must be up to date
#
# The lesson shows each rule type and its parameters.
#
# Try it:
#     uv run cicd-lab main_ruleset
#     cd playground/main_ruleset && cat .github/workflows/ci.yml
# Check it: press v in cicd-learn.

name: protect-main
target: branch
enforcement: disabled
conditions:
  ref_name:
    include: []
    exclude: []
rules:
  - type: deletion
  # TODO: no force pushes
  - type: pull_request
    parameters:
      required_approving_review_count: 0
      dismiss_stale_reviews_on_push: false
      require_code_owner_review: false
      require_last_push_approval: false
      required_review_thread_resolution: false
  # TODO: the required check
~~~~

**Solution.** The complete ruleset, with the key names of GitHub's rulesets API.

file: `solutions/stage8/main_ruleset.yml`

~~~~yml
name: protect-main
target: branch
enforcement: active
conditions:
  ref_name:
    include: ["~DEFAULT_BRANCH"]
    exclude: []
rules:
  - type: deletion
  - type: non_fast_forward
  - type: pull_request
    parameters:
      required_approving_review_count: 1
      dismiss_stale_reviews_on_push: true
      require_code_owner_review: false
      require_last_push_approval: false
      required_review_thread_resolution: false
  - type: required_status_checks
    parameters:
      strict_required_status_checks_policy: true
      required_status_checks:
        - context: ci-ok
~~~~

**Passes when all of these hold.**

- rules are active: `enforcement` equals `active`
- default branch: `conditions.ref_name.include` equals `['~DEFAULT_BRANCH']`
- no deletion: `rules.deletion` exists
- no force push: `rules.non_fast_forward` exists
- one approval: `rules.pull_request.parameters.required_approving_review_count` equals `1`
- new push removes approvals: `rules.pull_request.parameters.dismiss_stale_reviews_on_push` equals `True`
- ci-ok is required: `rules.required_status_checks.parameters.required_status_checks` equals `[{'context': 'ci-ok'}]`
- branch must be up to date: `rules.required_status_checks.parameters.strict_required_status_checks_policy` equals `True`

**The untouched scaffold fails because:** The ruleset is disabled and matches no branch.

**Hints.**

file: `hints/stage8/main_ruleset.md`

~~~~markdown
## Hint 1

Two values change at the top, two rules are missing, and two parameters of the pull request rule change.

## Hint 2

A force push is a push that is not a fast-forward, and the rule is named after that. The checks rule has two parameters: a list of checks, each with a `context`, and `strict_required_status_checks_policy`.

## Hint 3

```yaml
  - type: non_fast_forward
  - type: required_status_checks
    parameters:
      strict_required_status_checks_policy: true
      required_status_checks:
        - context: ci-ok
```

Also set `enforcement: active`, `include: ["~DEFAULT_BRANCH"]`, one approval, and `dismiss_stale_reviews_on_push: true`.
~~~~

### 8.3 `versions_and_releases` — Versions, tags and releases (lesson)

**Goal.** The learner can choose the next version number, tag it, and let a workflow publish the release.

**Page.** `lessons/stage8/versions_and_releases.md`

**Sections.**

1. Major, minor, patch: a data repo example for each (a renamed column, a new model, a fixed typo)
2. The version is in one place: `pyproject.toml`. `uv version` prints it, `uv version 2.0.0` sets it and updates `uv.lock`
3. The changelog is for people: what changed for the readers of the tables
4. An annotated tag marks one commit. Do not move a tag that you pushed
5. `on: push: tags: ["v*"]` starts the release workflow
6. Check that the tag and `pyproject.toml` agree before publishing
7. `gh release create` needs `contents: write`

**Diagram.** A line of commits on main with two flags, v1.3.0 and v1.4.0. The second flag has an arrow to the release workflow, and from there to a box with release notes.

**Worked example.** The 1.3.0 release of stays: its changelog entry, its commit, its tag.

### 8.4 `cut_release` — Cut a release (exercise)

**Goal.** Choose the right next version, then record it in pyproject.toml, the changelog, a commit and a tag.

**Lesson page.** `versions_and_releases`. **Learner's file goes to** `release.sh` in the practice repo. **Variants under it:** `unreleased`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage8/cut_release.sh`

~~~~sh
# Exercise: Cut a release
#
# Goal: release what is in the repo.
#
# The current version is 1.3.0. CHANGELOG.md has a section "## Unreleased" with
# the news since then. Read it: is the next version a major, a minor or a patch?
#
# Write the commands that:
#   1. set the new version with `uv version` (it also updates uv.lock)
#   2. replace the heading "## Unreleased" with the new version, for example
#      "## 9.9.9" (the line `python - <<EOF` below shows one way)
#   3. commit everything with the message: Release <version>
#   4. create the annotated tag v<version> on that commit
#
# Try it:
#     uv run cicd-lab cut_release
#     cd playground/cut_release && cat CHANGELOG.md && bash release.sh && git log --oneline --decorate
# Check it: press v in cicd-learn.

set -e
version="1.3.0"  # TODO: the next version

# TODO: set the version in pyproject.toml

python - <<EOF
from pathlib import Path
log = Path("CHANGELOG.md")
log.write_text(log.read_text().replace("## Unreleased", "## $version"))
EOF

# TODO: commit and tag
~~~~

**Solution.** 1.4.0, uv version, commit of three files, annotated tag.

file: `solutions/stage8/cut_release.sh`

~~~~sh
set -e
version="1.4.0"

uv version "$version"

python - <<EOF
from pathlib import Path
log = Path("CHANGELOG.md")
log.write_text(log.read_text().replace("## Unreleased", "## $version"))
EOF

git add pyproject.toml uv.lock CHANGELOG.md
git commit -m "Release $version"
git tag -a "v$version" -m "Release $version"
~~~~

**Passes when all of these hold.**

- script runs: `bash release.sh` exits 0
- right version: `git show HEAD:pyproject.toml` exits 0, output matches `^version = "1\.4\.0"$`
- lock file agrees: `uv lock --check --offline` exits 0
- changelog: `! git show HEAD:CHANGELOG.md | grep "^## Unreleased" && git show HEAD:CHANGELOG.md | grep -x "## $(uv version --short)"` exits 0
- commit message: `test "$(git log -1 --format=%s)" = "Release $(uv version --short)"` exits 0
- annotated tag: `git cat-file -t "v$(uv version --short)"` exits 0, output matches `^tag$`
- tag is on the release commit: `test "$(git rev-parse "v$(uv version --short)^{commit}")" = "$(git rev-parse HEAD)"` exits 0
- nothing left over: `test -z "$(git status --porcelain)"` exits 0

**The untouched scaffold fails because:** The version is still 1.3.0, and there is no commit and no tag.

**Hints.**

file: `hints/stage8/cut_release.md`

~~~~markdown
## Hint 1

The news is a new model and a faster build. Nobody has to change anything. That is the middle number.

## Hint 2

`uv version 1.4.0` changes two files. Stage them together with the changelog. An annotated tag needs `-a` and a message.

## Hint 3

```bash
version="1.4.0"
uv version "$version"
# ... the changelog step ...
git add pyproject.toml uv.lock CHANGELOG.md
git commit -m "Release $version"
git tag -a "v$version" -m "Release $version"
```
~~~~

### 8.5 `release_workflow` — Publish from a tag (exercise)

**Goal.** Start a workflow from a version tag, refuse a tag that disagrees with the code, and create a release.

**Lesson page.** `versions_and_releases`. **Learner's file goes to** `.github/workflows/release.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage8/release_workflow.yml`

~~~~yml
# Exercise: Publish from a tag
#
# Goal: when somebody pushes a tag such as v1.3.0, publish a release.
#
#   1. Start on tags that begin with v, and on nothing else.
#   2. Give the workflow only the permission contents: write, at the top of the
#      file. gh needs it.
#   3. In the step "Check the version", stop with an error unless the tag is
#      the letter v plus the version in pyproject.toml. `uv version --short`
#      prints that version. GITHUB_REF_NAME holds the tag.
#   4. Run the tests before publishing.
#
# The last step is written for you.
#
# Try it:
#     uv run cicd-lab release_workflow
#     cd playground/release_workflow && actionlint
# Check it: press v in cicd-learn.

name: Release
on: push

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Check the version
        run: echo "tag $GITHUB_REF_NAME, version $(uv version --short)"
      # TODO: the tests
      - name: Create the release
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh release create "$GITHUB_REF_NAME" --verify-tag --generate-notes
~~~~

**Solution.** Tag filter, contents: write, a `test` comparison, pytest before the release.

file: `solutions/stage8/release_workflow.yml`

~~~~yml
name: Release
on:
  push:
    tags: ["v*"]

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Check the version
        run: |
          echo "tag $GITHUB_REF_NAME, version $(uv version --short)"
          test "$GITHUB_REF_NAME" = "v$(uv version --short)"
      - run: uv run pytest
      - name: Create the release
        env:
          GH_TOKEN: ${{ github.token }}
        run: gh release create "$GITHUB_REF_NAME" --verify-tag --generate-notes
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- starts on a version tag: event `push`, tag `v1.3.0`: the workflow starts
- not on other tags: event `push`, tag `nightly`: the workflow does not start
- not on branches: event `push`, branch `main`: the workflow does not start
- permissions: `permissions` equals `{'contents': 'write'}`
- matching tag is released: offline run, event `push`, ref `refs/tags/v1.3.0`: `release` success; log of `release` matches `(?s)2 passed.*gh release create v1\.3\.0`; `fixtures/bin/gh` stands in for gh
- wrong tag is refused: offline run, event `push`, ref `refs/tags/v2.0.0`: `release` failure; log of `release` does not match `^gh release create`; `fixtures/bin/gh` stands in for gh
- broken code is not released: offline run, event `push`, ref `refs/tags/v1.3.0` on a fresh repo with `bad_test`: `release` failure; log of `release` does not match `^gh release create`; `fixtures/bin/gh` stands in for gh

**The untouched scaffold fails because:** The workflow starts on every push, and nothing compares the tag with the version.

**Hints.**

file: `hints/stage8/release_workflow.md`

~~~~markdown
## Hint 1

`push` can filter on `tags` just as it does on `branches`. With only `tags` there, pushes to branches do not start the workflow.

## Hint 2

`test "$a" = "$b"` ends with exit code 1 when the two texts differ, and that fails the step.

## Hint 3

```yaml
on:
  push:
    tags: ["v*"]

permissions:
  contents: write
```

In the version step: `test "$GITHUB_REF_NAME" = "v$(uv version --short)"`. After it: `- run: uv run pytest`
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- What a ruleset on main can require: a pull request, reviews, green checks, no force pushes
- A required check is matched by the job's name; a matrix job has one name per version
- A skipped job counts as success; a skipped workflow stays pending
- Semantic versions: when to raise major, minor and patch
- Annotated tags versus branches: what moves and what stays
- A workflow that starts on a tag, and why it compares the tag with pyproject.toml
- `contents: write` is needed to create a release


## Stage 9 — Deploy

2 lessons, 3 exercises. Quiz: `quiz/stage9.yaml`, attached to `full_pipeline`.

### 9.1 `safe_deploys` — Deploy without breaking what works (lesson)

**Goal.** The learner can describe a deploy that builds aside, tests, switches, and can be undone.

**Page.** `lessons/stage9/safe_deploys.md`

**Sections.**

1. What production is here: a folder of releases with a link named `current` that readers open. In your job it may be a warehouse schema, a bucket or a server
2. Build the new version next to the old one
3. Smoke test: a few quick questions on the finished result
4. Switch: one short step (`ln -sfn` on a Mac is not a single step)
5. If anything fails before the switch, nobody notices
6. Run it twice: the result is the same
7. Going back: point `current` at the release before

**Diagram.** The folder releases/ with 1.2.1, 1.3.0 and 1.4.0. The link `current` moves from 1.3.0 to 1.4.0 only after a tick on the smoke test. A dashed arrow shows the way back.

**Worked example.** The app exports every booking as pending. Each status is an allowed value, so all dbt tests pass, but the smoke test finds no revenue and stops the switch.

### 9.2 `deploy_script` — Write a deploy that can fail safely (exercise)

**Goal.** Build a release aside, smoke-test it, and switch to it only if it is good.

**Lesson page.** `safe_deploys`. **Learner's file goes to** `scripts/deploy.sh` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage9/deploy_script.sh`

~~~~sh
# Exercise: Write a deploy that can fail safely
#
# Goal: deploy a new warehouse file without ever showing readers a broken one.
#
# The script gets two variables: VERSION, and DEPLOY_DIR, the production folder
# (a full path). Readers always open $DEPLOY_DIR/current/stays.duckdb.
#
# The build step is written for you. It builds into $new, a side folder.
# The `ln` line above the build is a mistake: it moves the link too early.
# Take it out. After the build:
#   1. run the smoke test on the new file:
#        python scripts/smoke_test.py <path to stays.duckdb>
#   2. only if it passes, move the file into the folder $release, then point
#      the link $DEPLOY_DIR/current at $release
#   3. deploying the same version twice must work
#
# If the build or the smoke test fails, the script must end with an error, and
# the file that readers open must not change, even when you deploy the live
# version again.
#
# Try it:
#     source .venv/bin/activate
#     uv run cicd-lab deploy_script
#     cd playground/deploy_script && DEPLOY_DIR=$PWD/site VERSION=1.3.0 bash scripts/deploy.sh; ls -l site
# Check it: press v in cicd-learn.

release="$DEPLOY_DIR/releases/$VERSION"
new="$DEPLOY_DIR/releases/.new"
rm -rf "$new"
mkdir -p "$new"
ln -sfn "$release" "$DEPLOY_DIR/current"

cd warehouse
STAYS_DB="$new/stays.duckdb" dbt build --target prod
cd ..

echo "deployed $VERSION"
~~~~

**Solution.** set -euo pipefail, smoke test, then the link.

file: `solutions/stage9/deploy_script.sh`

~~~~sh
set -euo pipefail

release="$DEPLOY_DIR/releases/$VERSION"
new="$DEPLOY_DIR/releases/.new"
rm -rf "$new"
mkdir -p "$new"

cd warehouse
STAYS_DB="$new/stays.duckdb" dbt build --target prod
cd ..

python scripts/smoke_test.py "$new/stays.duckdb"
mkdir -p "$release"
mv "$new/stays.duckdb" "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
~~~~

**Passes when all of these hold.**

- first deploy: `DEPLOY_DIR="$PWD/site" VERSION=1.3.0 bash scripts/deploy.sh && test "$(basename "$(readlink site/current)")" = 1.3.0 && python scripts/smoke_test.py site/current/stays.duckdb` exits 0, output matches `4 cities`
- same version again: `echo stale > site/current/stays.duckdb && ln -f site/current/stays.duckdb still_open.duckdb && DEPLOY_DIR="$PWD/site" VERSION=1.3.0 bash scripts/deploy.sh && test "$(basename "$(readlink site/current)")" = 1.3.0 && test ! -e site/current/1.3.0 && python scripts/smoke_test.py site/current/stays.duckdb` exits 0, output matches `4 cities`
- the open file is not written into: `grep -qx stale still_open.duckdb` exits 0. Before the second deploy, the check above also makes `still_open.duckdb`, a hard link to the live file. `cp` writes into that file, `mv` does not
- new version: `DEPLOY_DIR="$PWD/site" VERSION=1.4.0 bash scripts/deploy.sh && test "$(basename "$(readlink site/current)")" = 1.4.0` exits 0
- a warehouse without revenue does not go live: `sed "s/,paid,/,pending,/" warehouse/seeds/raw_bookings.csv > b.csv && mv b.csv warehouse/seeds/raw_bookings.csv && ! DEPLOY_DIR="$PWD/site" VERSION=1.5.0 bash scripts/deploy.sh && test "$(basename "$(readlink site/current)")" = 1.4.0` exits 0, output matches `smoke test failed`
- a failed redeploy keeps the live file: with the revenue gone, `! DEPLOY_DIR="$PWD/site" VERSION=1.4.0 bash scripts/deploy.sh && python scripts/smoke_test.py site/current/stays.duckdb` exits 0, output matches `4 cities`
- failed build does not go live: `git checkout -q warehouse/seeds && echo "select broken from nowhere" > warehouse/models/marts/city_revenue.sql && ! DEPLOY_DIR="$PWD/site" VERSION=1.6.0 bash scripts/deploy.sh && test "$(basename "$(readlink site/current)")" = 1.4.0` exits 0

**The untouched scaffold fails because:** The link moves before the build, there is no smoke test, and a failed build does not stop the script.

**Hints.**

file: `hints/stage9/deploy_script.md`

~~~~markdown
## Hint 1

Look at three things: when the link moves, how the new file gets from `$new` to `$release`, and what the script does after a command fails.

## Hint 2

`set -euo pipefail` at the top stops the script at the first failure. Smoke test the file in `$new`, then use `mkdir -p`, `mv` and `ln`, in that order. Move the `ln` line below the smoke test.

## Hint 3

Start with `set -euo pipefail`. End with:

```bash
python scripts/smoke_test.py "$new/stays.duckdb"
mkdir -p "$release"
mv "$new/stays.duckdb" "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
```

and delete the `ln` line at the top.
~~~~

### 9.3 `deploy_from_ci` — Let CI do the deploy (lesson)

**Goal.** The learner can add a deploy job that runs once per merge, one at a time, after all checks.

**Page.** `lessons/stage9/deploy_from_ci.md`

**Sections.**

1. `needs` plus `if`: after the checks, on main only
2. `environment: production`: its own secrets, and an approval step. On Free, Pro and Team plans required reviewers work in public repos only
3. `concurrency: { group: deploy, cancel-in-progress: false }`: one deploy at a time. A newer waiting run replaces an older waiting one
4. In this course `site/` stands in for production, and it disappears with the runner. In a real job `DEPLOY_DIR` points at storage that outlives the runner, or the deploy writes to the production schema of a warehouse
5. Upload the manifest and the database as `prod-state`: this is what the slim job in Stage 7 downloads
6. The gate job `ci-ok`: `if: always()`, then check every `needs.<job>.result`
7. The whole path once more: hook, pull request, checks, gate, merge, deploy, smoke test, release
8. What to learn next

**Diagram.** The complete pipeline on one line, from `git commit` to `current -> 1.4.0`, with the file that controls each part written below it.

**Worked example.** Two merges one minute apart, with and without a concurrency group: overlapping deploys, then a queue.

### 9.4 `deploy_job` — Deploy from the pipeline (exercise)

**Goal.** Add a deploy job that waits for checks, runs only on main, and never overlaps with another deploy.

**Lesson page.** `deploy_from_ci`. **Learner's file goes to** `.github/workflows/deploy.yml` in the practice repo. **Variants under it:** `deploy_kit`.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage9/deploy_job.yml`

~~~~yml
# Exercise: Deploy from the pipeline
#
# Goal: complete the job `deploy`.
#
#   1. It waits for `check`, and runs only for the branch main. The workflow can
#      also be started by hand on another branch: there it must be skipped.
#   2. It belongs to the environment `production`.
#   3. Only one deploy runs at a time, and a running deploy is never cancelled.
#      Use the concurrency group `deploy-production` on the job.
#   4. After the deploy it uploads two files as the artifact prod-state:
#        warehouse/target/manifest.json
#        site/current/stays.duckdb
#      If a file is missing, the step fails.
#
# Try it:
#     uv run cicd-lab deploy_job
#     cd playground/deploy_job && actionlint
# Check it: press v in cicd-learn.

name: Deploy
on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest

  deploy:
    # TODO: when, where, one at a time
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Deploy the warehouse
        run: |
          export VERSION="$(uv version --short)"
          DEPLOY_DIR="$PWD/site" uv run bash scripts/deploy.sh
          mkdir prod-state
          cp warehouse/target/manifest.json site/current/stays.duckdb prod-state/
      # TODO: upload the folder prod-state
~~~~

**Solution.** needs, if, environment, concurrency, upload.

file: `solutions/stage9/deploy_job.yml`

~~~~yml
name: Deploy
on:
  push:
    branches: [main]
  workflow_dispatch:

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest

  deploy:
    needs: check
    if: github.ref == 'refs/heads/main'
    environment: production
    concurrency:
      group: deploy-production
      cancel-in-progress: false
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Deploy the warehouse
        run: |
          export VERSION="$(uv version --short)"
          DEPLOY_DIR="$PWD/site" uv run bash scripts/deploy.sh
          mkdir prod-state
          cp warehouse/target/manifest.json site/current/stays.duckdb prod-state/
      - uses: actions/upload-artifact@v7
        with:
          name: prod-state
          path: prod-state/
          if-no-files-found: error
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- main is deployed: offline run, event `push`: `check` success, `deploy` success; log of `deploy` matches `deployed 1.3.0`; `deploy` uploads `prod-state`
- another branch is not: offline run, event `workflow_dispatch`, ref `refs/heads/try-something`: `check` success, `deploy` skipped
- failed checks stop the deploy: offline run, event `push` on a fresh repo with `bad_test`: `check` failure, `deploy` skipped
- environment: `jobs.deploy.environment` is one of `['production', {'name': 'production'}]`
- one deploy at a time: `jobs.deploy.concurrency` is one of `['deploy-production', {'group': 'deploy-production'}, {'group': 'deploy-production', 'cancel-in-progress': False}]`
- missing files are an error: job `deploy` has a step for `actions/upload-artifact` whose `with.if-no-files-found` matches `^error$` whose `with.path` matches `prod-state`

**The untouched scaffold fails because:** The deploy job runs at the same time as the checks, on every branch.

**Hints.**

file: `hints/stage9/deploy_job.md`

~~~~markdown
## Hint 1

Four keys go on the job, next to `runs-on`: `needs`, `if`, `environment` and `concurrency`.

## Hint 2

The full name of the branch is in `github.ref`: `refs/heads/main`. `concurrency` takes a `group` and `cancel-in-progress`.

## Hint 3

```yaml
    needs: check
    if: github.ref == 'refs/heads/main'
    environment: production
    concurrency:
      group: deploy-production
      cancel-in-progress: false
```

```yaml
      - uses: actions/upload-artifact@v7
        with:
          name: prod-state
          path: prod-state/
          if-no-files-found: error
```
~~~~

### 9.5 `full_pipeline` — The whole pipeline (exercise)

**Goal.** Write a complete CI workflow for a data repo from an almost empty file.

**Lesson page.** `deploy_from_ci`. **Learner's file goes to** `.github/workflows/ci.yml` in the practice repo.

**Task and scaffold.** The comment block is the task, word for word.

file: `originals/stage9/full_pipeline.yml`

~~~~yml
# Exercise: The whole pipeline
#
# Goal: write the CI workflow of the stays repo. Use what you learned.
#
#   1. It starts on pull requests into main and on pushes to main.
#      It may only read the code: say so at the top of the file.
#   2. `lint` runs ruff check, ruff format --check, and sqlfluff on
#      warehouse/models.
#   3. `test` runs pytest on Python 3.12 and 3.13, and lets both finish.
#   4. `warehouse` waits for lint and test, and runs dbt build with the target ci.
#   5. `ci-ok` is the one check that the branch rule requires. It needs the other
#      three and always runs. It fails unless all three succeeded.
#
# Try it:
#     uv run cicd-lab full_pipeline
#     cd playground/full_pipeline && actionlint
# Check it: press v in cicd-learn.

name: CI
on: workflow_dispatch

jobs:
  ci-ok:
    runs-on: ubuntu-latest
    steps:
      - run: echo "everything is fine"
~~~~

**Solution.** Four jobs with a matrix, needs, and an always() gate.

file: `solutions/stage9/full_pipeline.yml`

~~~~yml
name: CI
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]

permissions:
  contents: read

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run sqlfluff lint warehouse/models

  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13"]
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          python-version: ${{ matrix.python-version }}
      - run: uv sync --locked
      - run: uv run pytest

  warehouse:
    needs: [lint, test]
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run dbt build --target ci
        working-directory: warehouse

  ci-ok:
    needs: [lint, test, warehouse]
    if: always()
    runs-on: ubuntu-latest
    steps:
      - run: |
          test "${{ needs.lint.result }}" = success
          test "${{ needs.test.result }}" = success
          test "${{ needs.warehouse.result }}" = success
~~~~

**Passes when all of these hold.**

- actionlint: actionlint prints nothing and exits 0
- pull requests into main: event `pull_request`, branch `main`, files `['README.md']`: the workflow starts
- no pull requests into other branches: event `pull_request`, branch `release`: the workflow does not start
- pushes to main: event `push`, branch `main`, files `['README.md']`: the workflow starts
- no pushes to other branches: event `push`, branch `try-something`: the workflow does not start
- read-only: `permissions` equals `{'contents': 'read'}`
- two Python versions: `jobs.test.strategy.matrix.python-version` equals `['3.12', '3.13']`
- both versions finish: `jobs.test.strategy.fail-fast` equals `False`
- setup-uv gets the version: job `test` has a step for `astral-sh/setup-uv` whose `with.python-version` matches `^\$\{\{\s*matrix\.python-version\s*\}\}$`
- clean repo is green: offline run, event `pull_request`: `lint` success, `test` success, `warehouse` success, `ci-ok` success; log of `warehouse` matches `ci\.city_revenue`
- unused import is red: offline run, event `pull_request` on a fresh repo with `bad_python`: `lint` failure, `test` success, `warehouse` skipped, `ci-ok` failure
- bad format is red: offline run, event `pull_request` on a fresh repo with `bad_format`: `lint` failure, `ci-ok` failure
- bad SQL is red: offline run, event `pull_request` on a fresh repo with `bad_sql`: `lint` failure, `ci-ok` failure
- broken test is red: offline run, event `pull_request` on a fresh repo with `bad_test`: `lint` success, `test` failure, `warehouse` skipped, `ci-ok` failure
- bad data is red: offline run, event `pull_request` on a fresh repo with `bad_city`: `warehouse` failure, `ci-ok` failure

**The untouched scaffold fails because:** The only job always succeeds, and the workflow starts by hand only.

**Hints.**

file: `hints/stage9/full_pipeline.md`

~~~~markdown
## Hint 1

Build it job by job, and run actionlint after each one. Your files from split_jobs, python_matrix and dbt_job have most of the lines.

## Hint 2

`ci-ok` needs `if: always()`. Without it, the job is skipped when another job fails, and a skipped job counts as success. The result of a job is `needs.<job>.result`: success, failure, cancelled or skipped.

## Hint 3

The gate job:

```yaml
  ci-ok:
    needs: [lint, test, warehouse]
    if: always()
    runs-on: ubuntu-latest
    steps:
      - run: |
          test "${{ needs.lint.result }}" = success
          test "${{ needs.test.result }}" = success
          test "${{ needs.warehouse.result }}" = success
```

The other three are the jobs from Stage 5, with the sqlfluff step added to `lint` and `--target ci` added to dbt.
~~~~

### Quiz topics

Write one or two questions per topic (8 to 12 in all).

- Deploy only what passed the checks, and only from main
- Build next to the old version, test, then switch
- What a smoke test is, and how it differs from the tests before the merge
- Why a deploy script must be safe to run twice
- How to go back: point `current` at the release before
- `environment: production`: a place for deploy secrets and approval
- `concurrency` with `cancel-in-progress: false`: one deploy at a time, never cut off halfway
- `if: always()` on the gate job, and never on the deploy job


## Risks and open points

- **Time.** Exercises with several dbt or workflow runs take 5 to 20 seconds to verify. `deploy_script` is the slowest, with five dbt builds. Tell learners in the task's lesson that this is normal.
- **`exclude-newer`.** The practice repo and the course both use the same cut-off date, so they resolve to the same packages and uv's cache serves both. When you raise a version, change the date in both `pyproject.toml` files, run `uv lock` in both, update the version table, `ready_check`, the hook versions, and rebuild the image.
- **The runner image needs `fixtures/stays/pyproject.toml` and `uv.lock` in its build context.** Copy them to `docker/runner/` when they change, and add a test that the copies are equal.
- **CI of this repo.** The act exercises need Docker and act. Install act 0.2.99 and build the image in the workflow, or skip those three items there.
- **GitHub facts age.** `ubuntu-latest`, action versions and plan limits change. The lessons should say when they were checked.
- **Windows.** The course runs in WSL only. Docker Desktop must have WSL integration on for Stage 6.
- **`cut_release` and `hook_blocks_commit` in the lab** use the learner's own git name and email. learn_git_github sets them.

## How to unpack this file

This was done on 2026-12-22. It is kept as a record: do not run it again.

Save this script outside the repo and run it with the repo root as its argument. It writes every `file:` block, and it makes `exercises/` from `originals/`.

```python
import re, shutil, sys
from pathlib import Path

root = Path(sys.argv[1])
spec = (root / "SPEC.md").read_text()
for name, body in re.findall(r"^file: `(.+?)`\n\n~~~~\w*\n(.*?)\n~~~~$", spec, re.M | re.S):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body + "\n")
shutil.copytree(root / "originals", root / "exercises", dirs_exist_ok=True)
(root / "fixtures/bin/gh").chmod(0o755)
(root / "verifier/__init__.py").touch()
(root / "cli/__init__.py").touch()
```

Then:

```bash
python fixtures/make_data.py
(cd fixtures/stays && uv lock)
cp fixtures/stays/pyproject.toml fixtures/stays/uv.lock docker/runner/
docker build -t cicd-runner:1 docker/runner
```

The rest of the skeleton (`build_lessons.py`, `tests/test_engine_smoke.py`, `GLOSSARY.md`, `LICENSE`, the CI workflow) comes from `python -m learn_engine new-course`. In the smoke test, add `playground` to the folders it does not copy.

## Appendix: files

file: `pyproject.toml`

~~~~toml
[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "cicd-learn"
version = "0.1.0"
description = "Learn CI/CD for data projects: an interactive terminal course."
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "learn-engine @ git+https://github.com/marks-mentorships/learn_engine@v0.1.1",
    "actionlint-py==1.7.12.25",
    "dbt-core==1.12.8",
    "dbt-duckdb==1.12.0",
    "duckdb==2.0.1",
    "pre-commit==4.7.0",
    "pytest==9.2.0",
    "ruff==0.17.8",
    "sqlfluff==4.6.1",
]

[project.scripts]
cicd-learn = "cli.main:app"
cicd-lab = "verifier.lab:main"

[tool.uv]
exclude-newer = "2026-12-20T00:00:00Z"

[tool.setuptools.packages.find]
where = ["."]
include = ["cli*", "verifier*"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
~~~~

file: `cli/main.py`

~~~~python
"""cicd-learn: Learn CI/CD for data projects."""

import shutil
from pathlib import Path

from learn_engine import Course, Hooks, run

from verifier.repo import RepoVerifier

ROOT = Path(__file__).resolve().parent.parent


def clear_playground(course: Course, yes: bool) -> None:
    shutil.rmtree(course.root / "playground", ignore_errors=True)


app = run(
    ROOT,
    name="cicd-learn",
    verifiers={"repo": RepoVerifier},
    hooks=Hooks(reset_steps=[clear_playground]),
    reset_warning="It also deletes playground/, where cicd-lab builds the practice repos.",
    skip_note="Every exercise stands on its own, so later ones still work.",
)

if __name__ == "__main__":
    app()
~~~~

file: `verifier/repo.py`

~~~~python
"""RepoVerifier: put the learner's file into a fresh copy of the practice repo and check what happens.

The practice repo is `fixtures/stays/`. An item says where the learner's file goes and what to check:

    verifier: repo
    repo_checks:
      target: .github/workflows/ci.yml     # path of the learner's file inside the repo
      variants: [messy_python]             # optional: folders in fixtures/variants/ copied over the repo first
      rules: [...]

Every rule may set `message:` (shown on failure) and `variant:` (run on a fresh repo with that folder on top).
Rules without `variant:` share one repo, so a later rule can look at what an earlier command left behind.

Rule types:
  data        Read a YAML, TOML or INI file (`file`, default the target) at `path` (list of keys; a map such as
              {id: ruff-check} picks the matching list entry) and apply one of equals, contains, matches, one_of, exists, absent.
  step        In `job`, find a step by `uses` (action name) or `run` (regex) and check `with`, `env`, `if` (regexes)
              and `after` (regex of a run command, or an action name, that must come earlier).
  text        The learner's file must match `has` and must not match `lacks` (regexes, comments removed).
  actionlint  actionlint reports nothing for the target.
  command     Run `cmd` in the repo; `exit` is 0 (default), "nonzero" or a number; `output` is a regex.
  triggers    Would GitHub start the workflow for `event`, `branch`, `tag`, `files`? `expect` is true or false.
  workflow    Run the workflow offline (verifier/workflow.py): `event`, `ref`, `expect: {job: result}`,
              `log: {job: regex}`, `not_log`, `uploads: {job: [names]}`, `secrets`.
  query       Run `sql` on the DuckDB file `db`; the rows must equal `expected`.
  answers     The learner's YAML file must equal `expected`. `versions` compares with `<tool> --version`.
  act_script  Same as command, for a script that calls act.
  act         Run the workflow in Docker with act; `expect` is success or failure; `job`, `event`, `log`, `secrets`.
"""

import configparser
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import yaml
from learn_engine import BaseVerifier, TestResult, VerifyResult, find_item_spec

from .workflow import Unsupported, load_workflow, run_workflow, triggers

ROOT = Path(os.environ.get("COURSE_ROOT", Path(__file__).parent.parent))
FIXTURES = ROOT / "fixtures"
TIMEOUT = 300  # seconds
# what a tool leaves behind when somebody runs it inside fixtures/
LEFTOVERS = shutil.ignore_patterns(".venv", "target", "logs", "*.duckdb*", "__pycache__", ".*_cache", ".user.yml")
RUNNER_IMAGE = "cicd-runner:1"
IDENTITY = {
    "GIT_AUTHOR_NAME": "An", "GIT_AUTHOR_EMAIL": "an@example.com",
    "GIT_COMMITTER_NAME": "An", "GIT_COMMITTER_EMAIL": "an@example.com",
    "GIT_AUTHOR_DATE": "2026-01-05T10:00:00+0000", "GIT_COMMITTER_DATE": "2026-01-05T10:00:00+0000",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true",
    # a commit starts maintenance in the background, and its lock file can vanish while the repo is being copied
    "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "maintenance.auto", "GIT_CONFIG_VALUE_0": "false",
}


def tool_env() -> dict:
    """The course's own tools first on PATH, the learner's git settings hidden, nothing interactive."""
    env = {**os.environ, **IDENTITY, "NO_COLOR": "1", "LC_ALL": "C.UTF-8", "DBT_SEND_ANONYMOUS_USAGE_STATS": "false",
           "PATH": os.pathsep.join([str(Path(sys.executable).parent), os.environ["PATH"]]),
           "PRE_COMMIT_HOME": str(ROOT / "playground" / ".cache" / "pre-commit"),
           "UV_PROJECT_ENVIRONMENT": str(ROOT / "playground" / ".cache" / "stays-venv")}
    for name in ("VIRTUAL_ENV", "GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GITHUB_ACTIONS", "CI", "DBT_TARGET"):
        env.pop(name, None)
    return env


def build_repo(item: dict, dest: Path, variant: str | None = None) -> Path:
    """Practice repo + the item's variants + the learner's file + one more variant, committed on `main`."""
    checks = item["repo_checks"]
    shutil.copytree(FIXTURES / "stays", dest, ignore=LEFTOVERS)
    for name in checks.get("variants", []):
        shutil.copytree(FIXTURES / "variants" / name, dest, dirs_exist_ok=True)
    target = dest / checks["target"]
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / item["exercise"], target)
    if variant:
        shutil.copytree(FIXTURES / "variants" / variant, dest, dirs_exist_ok=True)
    env = tool_env()
    for args in (["init", "-q", "-b", "main"], ["add", "-A"], ["commit", "-q", "-m", "Start the stays repo"]):
        subprocess.run(["git", *args], cwd=dest, env=env, check=True, capture_output=True)
    return dest


def read_data(path: Path):
    if path.suffix == ".toml":
        return tomllib.loads(path.read_text())
    if path.name == ".sqlfluff":
        ini = configparser.ConfigParser()
        ini.read_string(path.read_text())
        return {s: dict(ini[s]) for s in ini.sections()}
    if ".github/workflows" in path.as_posix():
        return load_workflow(path)
    return yaml.safe_load(path.read_text())


def _tail(text: str, lines: int = 12) -> str:
    text = re.sub(r"\x1b\[[0-9;]*m", "", text).strip()
    return "\n".join(text.splitlines()[-lines:])


class Context:
    def __init__(self, item: dict, tmp: Path):
        self.item, self.tmp, self.count = item, tmp, 0
        self.target = item["repo_checks"]["target"]
        self._shared: Path | None = None

    def repo(self, variant: str | None = None, fresh: bool = False) -> Path:
        if variant or fresh or not self._shared:
            self.count += 1
            repo = build_repo(self.item, self.tmp / f"repo{self.count}", variant)
            if variant or fresh:
                return repo
            self._shared = repo
        return self._shared


def _check_data(ctx, rule):
    file = rule.get("file", ctx.target)
    value = read_data(ctx.repo() / file)
    for key in rule["path"]:
        if isinstance(key, dict):  # {type: deletion} picks the list entry that has these values
            value = next((v for v in value or [] if isinstance(v, dict) and key.items() <= v.items()), None)
        elif isinstance(value, dict):
            value = value.get(key)
        else:
            value = value[key] if isinstance(value, list) and isinstance(key, int) and key < len(value) else None
    where = ".".join("/".join(map(str, k.values())) if isinstance(k, dict) else str(k) for k in rule["path"])
    if "equals" in rule:
        ok, want = value == rule["equals"], f"should be {rule['equals']!r}"
    elif "contains" in rule:
        have = value if isinstance(value, (list, dict)) else [value]
        need = rule["contains"] if isinstance(rule["contains"], list) else [rule["contains"]]
        ok, want = all(n in have for n in need), f"should include {need}"
    elif "matches" in rule:
        ok, want = value is not None and re.search(rule["matches"], str(value)) is not None, f"should match /{rule['matches']}/"
    elif "one_of" in rule:
        ok, want = value in rule["one_of"], f"should be one of {rule['one_of']}"
    elif "absent" in rule:
        ok, want = value is None, "should not be there"
    else:
        ok, want = value is not None, "is missing"
    return ok, f"{where} in {file} {want}, found {value!r}"


def _step_label(step: dict) -> str:
    return str(step.get("uses", "")).split("@")[0] or str(step.get("run", ""))


def _check_step(ctx, rule):
    jobs = read_data(ctx.repo() / ctx.target).get("jobs") or {}
    job = jobs.get(rule["job"])
    if not job:
        return False, f"there is no job named `{rule['job']}`"
    steps = job.get("steps") or []

    def find(pattern):
        return next((i for i, s in enumerate(steps)
                     if _step_label(s) == pattern or re.search(pattern, str(s.get("run", "")))), None)

    wanted = rule.get("uses") or rule["run"]
    at = find(wanted)
    if at is None:
        return False, f"job `{rule['job']}` has no step for `{wanted}`"
    step = steps[at]
    for block in ("with", "env"):
        for key, pattern in rule.get(block, {}).items():
            value = (step.get(block) or {}).get(key)
            if value is None or not re.search(pattern, str(value).strip()):
                return False, f"step `{wanted}`: {block}.{key} should match /{pattern}/, found {value!r}"
    if "if" in rule and not re.search(rule["if"], str(step.get("if", ""))):
        return False, f"step `{wanted}`: `if:` should match /{rule['if']}/, found {step.get('if')!r}"
    if "after" in rule:
        before = find(rule["after"])
        if before is None or before > at:
            return False, f"step `{wanted}` must come after `{rule['after']}`"
    return True, ""


def _check_text(ctx, rule):
    text = "\n".join(line for line in (ctx.repo() / rule.get("file", ctx.target)).read_text().splitlines()
                     if not line.lstrip().startswith(("#", "--")))
    if "has" in rule and not re.search(rule["has"], text, re.M):
        return False, f"the file should contain /{rule['has']}/"
    if "lacks" in rule and re.search(rule["lacks"], text, re.M):
        return False, f"the file should not contain /{rule['lacks']}/"
    return True, ""


def _check_actionlint(ctx, rule):
    # the shellcheck and pyflakes helpers depend on what is installed, so they stay off
    done = subprocess.run(["actionlint", "-no-color", "-oneline", "-shellcheck=", "-pyflakes=", ctx.target],
                          cwd=ctx.repo(), env=tool_env(), capture_output=True, text=True, timeout=TIMEOUT)
    return done.returncode == 0, _tail(done.stdout + done.stderr)


def _check_command(ctx, rule):
    repo = ctx.repo(rule.get("variant"))
    done = subprocess.run(["bash", "-c", rule["cmd"]], cwd=repo, env={**tool_env(), **rule.get("env", {})}, text=True,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=TIMEOUT)
    want = rule.get("exit", 0)
    ok = done.returncode != 0 if want == "nonzero" else done.returncode == want
    if ok and "output" in rule:
        ok = re.search(rule["output"], done.stdout, re.M) is not None
    return ok, f"`{rule['cmd']}` ended with exit code {done.returncode}\n{_tail(done.stdout)}"


def _check_triggers(ctx, rule):
    got = triggers(read_data(ctx.repo() / ctx.target), rule["event"], rule.get("branch", ""), rule.get("tag", ""),
                   rule.get("files", []))
    case = ", ".join(f"{k} {rule[k]}" for k in ("event", "branch", "tag", "files") if k in rule)
    return got == rule["expect"], f"for {case} the workflow {'starts' if got else 'does not start'}"


def _check_workflow(ctx, rule):
    repo = ctx.repo(rule.get("variant"), fresh=True)
    env = tool_env()
    if "fake_bin" in rule:  # stand-ins for tools that need GitHub, such as gh
        env["PATH"] = f"{FIXTURES / rule['fake_bin']}{os.pathsep}{env['PATH']}"
        env["COURSE_FIXTURES"] = str(FIXTURES)
    runs = run_workflow(load_workflow(repo / ctx.target), repo, event=rule.get("event", "push"),
                        ref=rule.get("ref", "refs/heads/main"), secrets=rule.get("secrets"), env=env)
    for job, want in rule.get("expect", {}).items():
        if job not in runs:
            return False, f"there is no job named `{job}`"
        if runs[job].result != want:
            detail = f" at step `{runs[job].failed_step}`\n{_tail(runs[job].log)}" if runs[job].failed_step else ""
            return False, f"job `{job}` ended as {runs[job].result}, expected {want}{detail}"
    for key, wanted in (("log", True), ("not_log", False)):
        for job, pattern in rule.get(key, {}).items():
            log = re.sub(r"\x1b\[[0-9;]*m", "", runs[job].log) if job in runs else ""
            if (re.search(pattern, log, re.M) is not None) != wanted:
                return False, f"the log of `{job}` should {'' if wanted else 'not '}contain /{pattern}/\n{_tail(log)}"
    for job, names in rule.get("uploads", {}).items():
        got = runs[job].uploads if job in runs else []
        if sorted(got) != sorted(names):
            return False, f"job `{job}` uploaded {got}, expected {names}"
    return True, ""


def _check_query(ctx, rule):
    import duckdb

    path = ctx.repo() / rule["db"]
    if not path.exists():
        return False, f"{rule['db']} does not exist"
    with duckdb.connect(str(path), read_only=True) as con:
        try:
            rows = [[str(v) for v in row] for row in con.execute(rule["sql"]).fetchall()]
        except duckdb.Error as e:
            return False, str(e)
    want = [[str(v) for v in row] for row in rule["expected"]]
    return rows == want, f"expected {want}, found {rows}"


def _check_answers(ctx, rule):
    given = read_data(ctx.repo() / ctx.target) or {}
    for tool in rule.get("versions", []):
        try:
            out = subprocess.run([tool, "--version"], env=tool_env(), capture_output=True, text=True, timeout=60).stdout
        except OSError:
            return False, f"`{tool}` is not installed"
        real = re.search(r"\d+\.\d+(\.\d+)?", out)
        if not real or str(given.get(tool, "")) != real.group():
            return False, f"{tool}: `{tool} --version` does not say {given.get(tool)!r}"
    for key, want in rule.get("expected", {}).items():
        if given.get(key) != want:
            return False, f"the answer for `{key}` is not right yet (found {given.get(key)!r})"
    return True, ""


def _act_problem() -> str:
    if not shutil.which("act") or not shutil.which("docker"):
        return "act and Docker are needed here. See the lesson for the install commands, or press s to skip."
    if subprocess.run(["docker", "image", "inspect", RUNNER_IMAGE], capture_output=True).returncode:
        return f"Start Docker, then build the image: docker build -t {RUNNER_IMAGE} docker/runner"
    return ""


def _check_act_script(ctx, rule):
    problem = _act_problem()
    return (False, problem) if problem else _check_command(ctx, rule)


def _check_act(ctx, rule):
    problem = _act_problem()
    if problem:
        return False, problem
    # .actrc in the practice repo picks the image, turns the network off and swaps setup-uv for a local copy
    cmd = ["act", rule.get("event", "push"), "-W", ctx.target, "--trust-project-actrc"]
    if "job" in rule:
        cmd += ["-j", rule["job"]]
    env = tool_env()
    for name, value in rule.get("secrets", {}).items():
        cmd += ["-s", name]
        env[name] = value
    done = subprocess.run(cmd, cwd=ctx.repo(rule.get("variant"), fresh=True), env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=TIMEOUT)
    if (done.returncode == 0) != (rule.get("expect", "success") == "success"):
        return False, f"act ended with exit code {done.returncode}\n{_tail(done.stdout)}"
    for key, wanted in (("log", True), ("not_log", False)):
        if key in rule and (re.search(rule[key], done.stdout, re.M) is not None) != wanted:
            return False, f"the act log should {'' if wanted else 'not '}contain /{rule[key]}/\n{_tail(done.stdout)}"
    return True, ""


RULES = {name[7:]: fn for name, fn in list(globals().items()) if name.startswith("_check_")}


class RepoVerifier(BaseVerifier):
    def verify(self, exercise_path: str) -> VerifyResult:
        result = VerifyResult(exercise_path=exercise_path, syntax_ok=True)
        item = find_item_spec(ROOT, exercise_path)
        with tempfile.TemporaryDirectory() as tmp:
            ctx = Context(item, Path(tmp).resolve())
            for rule in item["repo_checks"]["rules"]:
                try:
                    ok, detail = RULES[rule["type"]](ctx, rule)
                except (yaml.YAMLError, tomllib.TOMLDecodeError, configparser.Error) as e:
                    ok, detail = False, f"the file cannot be read: {e}"
                    result.tests.append(TestResult("file can be read", ok, detail))
                    return result
                except Unsupported as e:
                    ok, detail = False, f"this exercise cannot check that: {e}"
                except subprocess.TimeoutExpired:
                    ok, detail = False, f"took longer than {TIMEOUT} seconds"
                except (AttributeError, TypeError, KeyError) as e:
                    ok, detail = False, f"the file does not have the expected shape ({type(e).__name__}: {e})"
                message = "" if ok else f"{rule.get('message', '')} {detail}".strip()
                result.tests.append(TestResult(rule.get("name", rule["type"]), ok, message))
        return result
~~~~

file: `verifier/workflow.py`

~~~~python
"""Run a GitHub Actions workflow on this machine, without Docker and without GitHub.

A small stand-in for a runner. It is enough for the workflows in this course:
  - each job starts in its own empty folder; `actions/checkout` copies the repo into it
  - `run:` steps run in bash with the same flags GitHub uses
  - upload-artifact and download-artifact copy files between jobs
  - setup-uv, setup-python and cache do nothing (the tools are already here)
  - `if:`, `needs:`, `strategy.matrix`, `env:`, `${{ }}`, $GITHUB_OUTPUT and $GITHUB_ENV work
Any other action or expression raises Unsupported, so a check never passes by accident.
"""

import itertools
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import yaml

STEP_TIMEOUT = 180  # seconds
NO_OP_ACTIONS = {"astral-sh/setup-uv", "actions/setup-python", "actions/cache"}


class Unsupported(Exception):
    """The workflow uses something this small runner does not know."""


def load_workflow(path: Path) -> dict:
    """Parse a workflow. YAML 1.1 reads the key `on` as True, so put it back; make `on` a map."""
    data = yaml.safe_load(path.read_text()) or {}
    if not isinstance(data, dict):
        raise Unsupported("the file is not a YAML map")
    if True in data:
        data["on"] = data.pop(True)
    on = data.get("on")
    if isinstance(on, str):
        data["on"] = {on: None}
    elif isinstance(on, list):
        data["on"] = {name: None for name in on}
    return data


# --- triggers ---------------------------------------------------------------

def _glob(pattern: str) -> re.Pattern:
    """GitHub filter pattern: `*` stops at a slash, `**` does not."""
    out = ""
    for part in re.split(r"(\*\*/|\*\*|\*|\?)", pattern):
        out += {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}.get(part, re.escape(part))
    return re.compile(out + r"\Z")


def _matches(value: str, patterns: list[str]) -> bool:
    ok = False
    for p in patterns:  # order matters: a later `!pattern` takes a match away
        if p.startswith("!"):
            ok = ok and not _glob(p[1:]).match(value)
        else:
            ok = ok or bool(_glob(p).match(value))
    return ok


def _as_list(value) -> list:
    return [] if value is None else value if isinstance(value, list) else [value]


def triggers(workflow: dict, event: str, branch: str = "", tag: str = "", files: list[str] = ()) -> bool:
    """Would GitHub start this workflow for the event? `branch` is the base branch of a pull request."""
    on = workflow.get("on") or {}
    if event not in on:
        return False
    f = on[event] or {}
    if tag:
        if "tags" in f:
            return _matches(tag, _as_list(f["tags"]))
        return "branches" not in f and "branches-ignore" not in f
    if "branches" in f and not _matches(branch, _as_list(f["branches"])):
        return False
    if "branches-ignore" in f and _matches(branch, _as_list(f["branches-ignore"])):
        return False
    if event == "push" and "tags" in f and "branches" not in f and "branches-ignore" not in f:
        return False
    if "paths" in f and not any(_matches(x, _as_list(f["paths"])) for x in files):
        return False
    if "paths-ignore" in f and all(_matches(x, _as_list(f["paths-ignore"])) for x in files):
        return False
    return True


# --- expressions ------------------------------------------------------------

_TOKEN = re.compile(r"\s*(?:(?P<str>'(?:[^']|'')*')|(?P<num>\d+(?:\.\d+)?)|(?P<name>[A-Za-z_][\w.*-]*)|"
                    r"(?P<op>==|!=|&&|\|\||[!(),]))")


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def evaluate(expr: str, ctx: dict, status: str = "success"):
    """Evaluate `==`, `!=`, `&&`, `||`, `!`, names such as github.ref, and a few functions."""
    tokens, pos = [], 0
    expr = expr.strip()
    while pos < len(expr):
        m = _TOKEN.match(expr, pos)
        if not m:
            raise Unsupported(f"cannot read the expression `{expr}`")
        tokens.append((m.lastgroup, m.group(m.lastgroup)))
        pos = m.end()

    def peek():
        return tokens[0][1] if tokens else None

    def take(expected=None):
        if not tokens or (expected and tokens[0][1] != expected):
            raise Unsupported(f"cannot read the expression `{expr}`")
        return tokens.pop(0)

    def either():
        left = both()
        while peek() == "||":
            take()
            right = both()
            left = left or right
        return left

    def both():
        left = compare()
        while peek() == "&&":
            take()
            right = compare()
            left = left and right
        return left

    def compare():
        left = unary()
        if peek() in ("==", "!="):
            op = take()[1]
            same = _text(left).lower() == _text(unary()).lower()  # GitHub ignores case
            return same if op == "==" else not same
        return left

    def unary():
        if peek() == "!":
            take()
            return not unary()
        if peek() == "(":
            take()
            value = either()
            take(")")
            return value
        kind, value = take()
        if kind == "str":
            return value[1:-1].replace("''", "'")
        if kind == "num":
            return float(value) if "." in value else int(value)
        if kind != "name":
            raise Unsupported(f"cannot read the expression `{expr}`")
        if peek() == "(":
            return call(value)
        if value in ("true", "false", "null"):
            return {"true": True, "false": False, "null": None}[value]
        node = ctx
        for i, key in enumerate(value.split(".")):
            if i == 0 and key not in ctx:
                raise Unsupported(f"unknown name `{value}`")
            if key == "*":  # needs.*.result
                node = list(node.values()) if isinstance(node, dict) else node
            elif isinstance(node, list):
                node = [n.get(key) for n in node if isinstance(n, dict)]
            else:
                node = node.get(key) if isinstance(node, dict) else None
        return node

    def call(name):
        take("(")
        args = []
        while peek() != ")":
            args.append(either())
            if peek() == ",":
                take()
        take(")")
        functions = {
            "always": lambda: True,
            "success": lambda: status == "success",
            "failure": lambda: status == "failure",
            "cancelled": lambda: False,
            "startsWith": lambda a, b: _text(a).lower().startswith(_text(b).lower()),
            "endsWith": lambda a, b: _text(a).lower().endswith(_text(b).lower()),
            "contains": lambda a, b: b in a if isinstance(a, list) else _text(b).lower() in _text(a).lower(),
            "hashFiles": lambda *a: "0" * 64,
        }
        if name not in functions:
            raise Unsupported(f"unknown function `{name}()`")
        return functions[name](*args)

    result = either()
    if tokens:
        raise Unsupported(f"cannot read the expression `{expr}`")
    return result


def expand(text, ctx: dict) -> str:
    return re.sub(r"\$\{\{(.*?)\}\}", lambda m: _text(evaluate(m.group(1), ctx)), _text(text), flags=re.S)


def condition(expr, ctx: dict, status: str) -> bool:
    """An `if:` without a status function gets an invisible `success() &&` in front, as on GitHub."""
    if expr is None:
        return status == "success"
    if isinstance(expr, bool):
        return expr and status == "success"
    expr = str(expr).strip()
    if expr.startswith("${{") and expr.endswith("}}"):
        expr = expr[3:-2]
    value = bool(evaluate(expr, ctx, status))
    if not re.search(r"\b(always|failure|success|cancelled)\s*\(", expr):
        value = value and status == "success"
    return value


# --- running ----------------------------------------------------------------

@dataclass
class JobRun:
    result: str = "success"  # success | failure | skipped
    log: str = ""
    failed_step: str = ""
    outputs: dict = field(default_factory=dict)
    uploads: list[str] = field(default_factory=list)


def _combinations(job: dict) -> list[dict]:
    matrix = (job.get("strategy") or {}).get("matrix")
    if not matrix:
        return [{}]
    axes = {k: v for k, v in matrix.items() if k not in ("include", "exclude")}
    if "include" in matrix or "exclude" in matrix or not all(isinstance(v, list) for v in axes.values()):
        raise Unsupported("matrix include, exclude and expressions are not supported here")
    return [dict(zip(axes, values)) for values in itertools.product(*axes.values())]


def _order(jobs: dict) -> list[str]:
    done: list[str] = []
    while len(done) < len(jobs):
        ready = [j for j in jobs if j not in done and all(n in done for n in _as_list(jobs[j].get("needs")))]
        if not ready:
            raise Unsupported("`needs` names a job that does not exist, or goes in a circle")
        done += ready
    return done


def _read_pairs(path: Path) -> dict:
    return dict(line.split("=", 1) for line in path.read_text().splitlines() if "=" in line)


def run_workflow(workflow: dict, repo: Path, *, event: str = "push", ref: str = "refs/heads/main",
                 secrets: dict | None = None, env: dict | None = None) -> dict[str, JobRun]:
    """Run every job in `needs` order. Returns one JobRun per job id."""
    runs: dict[str, JobRun] = {}
    jobs = workflow.get("jobs") or {}
    github = {"event_name": event, "ref": ref, "ref_name": ref.split("/", 2)[-1], "sha": "a" * 40,
              "ref_type": "tag" if ref.startswith("refs/tags/") else "branch",
              "repository": "example/stays", "actor": "linh", "workflow": workflow.get("name", ""),
              "run_id": "1", "token": "offline-token", "base_ref": "main" if event == "pull_request" else "",
              "head_ref": "feature" if event == "pull_request" else "",
              "event": {"number": 7} if event == "pull_request" else {}}
    with tempfile.TemporaryDirectory() as tmp:
        artifacts = Path(tmp) / "artifacts"
        artifacts.mkdir()
        for job_id in _order(jobs):
            job, needs = jobs[job_id], _as_list(jobs[job_id].get("needs"))
            ctx = {"github": github, "secrets": {"GITHUB_TOKEN": "offline-token", **(secrets or {})},
                   "vars": {}, "runner": {"os": "Linux", "temp": tmp}, "steps": {}, "matrix": {},
                   "needs": {n: {"result": runs[n].result, "outputs": runs[n].outputs} for n in needs}}
            before = "success" if all(runs[n].result == "success" for n in needs) else "failure"
            if not condition(job.get("if"), {**ctx, "env": {}}, before):
                runs[job_id] = JobRun("skipped")
                continue
            total = JobRun()
            for i, combo in enumerate(_combinations(job)):
                work = Path(tmp) / f"{job_id}-{i}"
                work.mkdir()
                one = _run_job(workflow, job, {**ctx, "matrix": combo, "steps": {}}, repo, work, artifacts, env or dict(os.environ))
                total.log += one.log
                total.outputs.update(one.outputs)
                total.uploads += one.uploads
                if one.result == "failure":
                    total.result, total.failed_step = "failure", total.failed_step or one.failed_step
            if job.get("continue-on-error") is True:
                total.result = "success"
            runs[job_id] = total
    return runs


def _run_job(workflow, job, ctx, repo, work, artifacts, base_env) -> JobRun:
    run = JobRun()
    files = {}
    for name in ("GITHUB_OUTPUT", "GITHUB_ENV", "GITHUB_PATH", "GITHUB_STEP_SUMMARY"):
        fd, path = tempfile.mkstemp(dir=artifacts.parent)
        os.close(fd)
        files[name] = Path(path)
    job_env = {**(workflow.get("env") or {}), **(job.get("env") or {})}
    if "steps" not in job:
        raise Unsupported("a job needs `steps`")
    for step in job["steps"]:
        for name, value in _read_pairs(files["GITHUB_ENV"]).items():
            job_env[name] = value
        ctx["env"] = {k: expand(v, {**ctx, "env": {}}) for k, v in job_env.items()}
        ctx["env"].update({k: expand(v, ctx) for k, v in (step.get("env") or {}).items()})
        if not condition(step.get("if"), ctx, run.result):
            continue
        label = str(step.get("name") or step.get("run") or step.get("uses")).strip()
        try:
            code, log = _run_step(workflow, job, step, ctx, repo, work, artifacts, files, base_env, run)
        except subprocess.TimeoutExpired:
            code, log = 1, f"step took longer than {STEP_TIMEOUT} seconds\n"
        for secret in ctx["secrets"].values():
            log = log.replace(secret, "***") if secret else log
        run.log += f"##[group]{label}\n{log}"
        if step.get("id"):
            outputs = _read_pairs(files["GITHUB_OUTPUT"])
            ctx["steps"][step["id"]] = {"outputs": outputs, "outcome": "failure" if code else "success"}
        files["GITHUB_OUTPUT"].write_text("")
        if code:
            run.log += f"##[error]Process completed with exit code {code}.\n"
            if step.get("continue-on-error") is not True and run.result == "success":
                run.result, run.failed_step = "failure", label
    run.outputs = {k: expand(v, ctx) for k, v in (job.get("outputs") or {}).items()}
    return run


def _run_step(workflow, job, step, ctx, repo, work, artifacts, files, base_env, run) -> tuple[int, str]:
    if "uses" in step:
        return _run_action(step, ctx, repo, work, artifacts, run)
    defaults = {**((workflow.get("defaults") or {}).get("run") or {}), **((job.get("defaults") or {}).get("run") or {})}
    shell = step.get("shell", defaults.get("shell"))
    # GitHub: no `shell:` means `bash -e`; `shell: bash` adds `-o pipefail`
    flags = {None: ["-e"], "bash": ["--noprofile", "--norc", "-e", "-o", "pipefail"]}.get(shell)
    if flags is None:
        raise Unsupported(f"shell `{shell}` is not supported here")
    cwd = work / expand(step.get("working-directory", defaults.get("working-directory", ".")), ctx)
    if not cwd.is_dir():
        return 1, f"No such directory: {cwd.name}\n"
    script = artifacts.parent / "step.sh"
    script.write_text(expand(step["run"], ctx))
    github = {f"GITHUB_{k.upper()}": v for k, v in ctx["github"].items() if k not in ("token", "event")}
    env = {**base_env, "CI": "true", "GITHUB_ACTIONS": "true", **github, "GITHUB_WORKSPACE": str(work),
           "RUNNER_TEMP": ctx["runner"]["temp"], **{k: str(v) for k, v in files.items()}, **ctx["env"]}
    extra = files["GITHUB_PATH"].read_text().split()
    env["PATH"] = os.pathsep.join([*extra, env["PATH"]])
    done = subprocess.run(["bash", *flags, str(script)], cwd=cwd, env=env, text=True, timeout=STEP_TIMEOUT,
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return done.returncode, done.stdout


def _run_action(step, ctx, repo, work, artifacts, run) -> tuple[int, str]:
    name = str(step["uses"]).split("@")[0]
    options = {k: expand(v, ctx) for k, v in (step.get("with") or {}).items()}
    if name == "actions/checkout":
        shutil.copytree(repo, work, dirs_exist_ok=True, symlinks=True)
        return 0, ""
    if name in NO_OP_ACTIONS:
        return 0, ""
    if name == "actions/upload-artifact":
        dest = artifacts / options.get("name", "artifact")
        found = [p for line in options.get("path", "").split() for p in sorted(work.glob(line))]
        if not found:
            missing = options.get("if-no-files-found", "warn")
            return int(missing == "error"), "No files were found with the provided path.\n"
        if dest.exists():
            return 1, f"an artifact named {dest.name} already exists\n"
        dest.mkdir()
        # like GitHub: one path keeps the files below it, several keep the path from their common parent
        base = Path(os.path.commonpath([p if p.is_dir() else p.parent for p in found]))
        for p in found:
            target = dest / p.relative_to(base)
            shutil.copytree(p, target, dirs_exist_ok=True) if p.is_dir() else (
                target.parent.mkdir(parents=True, exist_ok=True), shutil.copy2(p, target))
        run.uploads.append(dest.name)
        return 0, ""
    if name == "actions/download-artifact":
        wanted = artifacts / options.get("name", "artifact")
        if not wanted.is_dir():
            return 1, f"Unable to download artifact(s): Artifact not found for name: {wanted.name}\n"
        shutil.copytree(wanted, work / options.get("path", "."), dirs_exist_ok=True)
        return 0, ""
    raise Unsupported(f"the action `{name}` cannot run offline")
~~~~

file: `verifier/lab.py`

~~~~python
"""cicd-lab: build the practice repo for one exercise, with your file in place, so you can run things by hand.

    uv run cicd-lab <exercise id> [--variant NAME]

The repo goes to playground/<exercise id>/ and is rebuilt from scratch each time. Edit the file in exercises/, not here.
"""

import argparse
import shutil
import sys

import yaml

from .repo import ROOT, build_repo


def main() -> None:
    parser = argparse.ArgumentParser(prog="cicd-lab", description=__doc__.split("\n\n")[0])
    parser.add_argument("id")
    parser.add_argument("--variant", help="also copy fixtures/variants/NAME into the repo")
    args = parser.parse_args()
    items = {i["id"]: i for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] for i in s["items"]}
    item = items.get(args.id)
    if not item or not item.get("repo_checks"):
        sys.exit(f"No exercise named {args.id!r}. Run `cicd-learn list` to see the ids.")
    if args.variant and not (ROOT / "fixtures" / "variants" / args.variant).is_dir():
        sys.exit(f"No variant named {args.variant!r}.")
    dest = ROOT / "playground" / item["id"]
    shutil.rmtree(dest, ignore_errors=True)
    dest.parent.mkdir(exist_ok=True)
    build_repo(item, dest, args.variant)
    print(f"Built playground/{item['id']}/ with your file at {item['repo_checks']['target']}")
    print(f"Next: cd playground/{item['id']}")


if __name__ == "__main__":
    main()
~~~~

file: `docker/runner/Dockerfile`

~~~~
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir uv==0.13.6
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /warm
COPY pyproject.toml uv.lock ./
RUN uv sync --locked && rm -rf .venv
ENV UV_OFFLINE=1
~~~~

file: `fixtures/make_data.py`

~~~~python
"""Write the raw CSV files of the stays repo and the three broken copies. Same seed, same files.

Run from the course root: python fixtures/make_data.py
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
SEEDS = Path("warehouse") / "seeds"
CITIES = ["Hanoi", "Hoi An", "Da Nang", "Sa Pa"]
START = date(2020, 1, 1)


def pick(rng, options):
    # only random() has a stable sequence across Python versions
    return options[int(rng.random() * len(options))]


def write(repo, name, header, rows):
    path = HERE / repo / SEEDS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def main():
    rng = random.Random(44)

    users = [
        (i, f"guest{i:02d}@example.com", START - timedelta(days=int(rng.random() * 200)))
        for i in range(1, 61)
    ]

    listings = []
    for i in range(1, 25):
        city = CITIES[i % 4]
        price = 10 + int(rng.random() * 80) * 0.5
        listings.append([i, f"Homestay {i:02d}", city, f"{price:.1f}"])
    listings[3][2] = "Hanio"  # listing 4: the typo from the city sheet
    listings[1][3] = "12,5"  # listing 2: a decimal comma

    bookings = []
    for i in range(1, 401):
        created = START + timedelta(days=(i - 1) * 90 // 400)
        user, listing = 1 + int(rng.random() * 60), 1 + int(rng.random() * 24)
        check_in = created + timedelta(days=1 + int(rng.random() * 30))
        check_out = check_in + timedelta(days=1 + int(rng.random() * 6))
        status = pick(rng, ["paid"] * 7 + ["pending"] * 2 + ["cancelled"])
        if i == 44:
            user, listing, created, status = 5, 2, date(2020, 1, 4), "paid"
        bookings.append((i, user, listing, check_in, check_out, status, created))

    listing_columns = ["id", "name", "city", "price_per_night"]
    booking_columns = [
        "id", "user_id", "listing_id", "check_in", "check_out", "status", "created_at",
    ]
    write("stays", "raw_users.csv", ["id", "email", "created_at"], users)
    write("stays", "raw_listings.csv", listing_columns, listings)
    write("stays", "raw_bookings.csv", booking_columns, bookings)

    bad_city = [row[:2] + ["Sapa Town"] + row[3:] if row[0] == 7 else row for row in listings]
    write("variants/bad_city", "raw_listings.csv", listing_columns, bad_city)
    booking_44 = bookings[43]
    write("variants/duplicate_booking", "raw_bookings.csv", booking_columns, [*bookings, booking_44])
    orphan = [row[:2] + (99,) + row[3:] if row[0] == 44 else row for row in bookings]
    write("variants/orphan_booking", "raw_bookings.csv", booking_columns, orphan)


if __name__ == "__main__":
    main()
~~~~

file: `fixtures/bin/gh`

~~~~
#!/usr/bin/env bash
# Offline stand-in for the GitHub CLI. The verifier puts it on PATH when a workflow calls gh.
set -e
[ -n "$GH_TOKEN" ] || { echo "gh: To use GitHub CLI in a GitHub Actions workflow, set the GH_TOKEN environment variable." >&2; exit 4; }
case "$1 $2" in
  "run list") echo 1001 ;;
  "run download")
    dir=.
    while [ $# -gt 0 ]; do case "$1" in -D|--dir) dir=$2; shift ;; esac; shift; done
    work=$(mktemp -d)
    cp -R "$COURSE_FIXTURES/stays" "$work/stays"
    (cd "$work/stays/warehouse" && dbt build --target prod --quiet)
    mkdir -p "$dir"
    cp "$work/stays/warehouse/target/manifest.json" "$work/stays/warehouse/stays.duckdb" "$dir/"
    rm -rf "$work" ;;
  "release create") echo "gh $*" ;;
  *) echo "gh $*: not available offline" >&2; exit 1 ;;
esac
~~~~

file: `fixtures/stays/.act/setup-uv/action.yml`

~~~~yaml
name: Set up uv (offline stand-in)
description: The practice runner image already has uv, so act uses this instead of downloading the real action
runs:
  using: composite
  steps:
    - run: uv --version
      shell: bash
~~~~

file: `fixtures/stays/.actrc`

~~~~
-P ubuntu-latest=cicd-runner:1
--pull=false
--network none
--local-repository astral-sh/setup-uv@v10.4.2=.act/setup-uv
--rm
~~~~

file: `fixtures/stays/.gitignore`

~~~~
.venv/
__pycache__/
.pytest_cache/
.ruff_cache/
*.duckdb
*.duckdb.wal
target/
logs/
.user.yml
~~~~

file: `fixtures/stays/.sqlfluff`

~~~~
[sqlfluff]
dialect = duckdb
templater = jinja
max_line_length = 88

[sqlfluff:templater:jinja]
apply_dbt_builtins = True

[sqlfluff:indentation]
tab_space_size = 4

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = lower
~~~~

file: `fixtures/stays/CHANGELOG.md`

~~~~markdown
# Changelog

## 1.3.0

- Add the `city_revenue` model.

## 1.2.1

- Fix the `Hanio` typo in listing cities.
~~~~

file: `fixtures/stays/README.md`

~~~~markdown
# stays

Data repo for a small homestay booking app in Hanoi. Guests book listings. Every booking is a row.

- `stays/`: Python helpers that clean raw values
- `tests/`: pytest tests for those helpers
- `warehouse/`: a dbt project that runs on DuckDB

The checks that GitHub Actions runs go in `.github/workflows/`. The course has you write them.
~~~~

file: `fixtures/stays/pyproject.toml`

~~~~toml
[project]
name = "stays"
version = "1.3.0"
description = "Data repo for a small homestay booking app in Hanoi"
requires-python = ">=3.12"
dependencies = [
    "dbt-core==1.12.8",
    "dbt-duckdb==1.12.0",
    "duckdb==2.0.1",
]

[dependency-groups]
dev = [
    "actionlint-py==1.7.12.25",
    "pre-commit==4.7.0",
    "pytest==9.2.0",
    "ruff==0.17.8",
    "sqlfluff==4.6.1",
]

[tool.uv]
package = false
exclude-newer = "2026-12-20T00:00:00Z"

[tool.ruff]
line-length = 88
target-version = "py312"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP"]

[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
~~~~

file: `fixtures/stays/scripts/check_api.py`

~~~~python
"""Check that the booking API token is set. The real call is left out here."""

import os
import sys

token = os.environ.get("BOOKING_API_TOKEN", "")
if not token:
    sys.exit("BOOKING_API_TOKEN is empty")
print(f"token found, {len(token)} characters")
~~~~

file: `fixtures/stays/scripts/report.py`

~~~~python
"""Print revenue per city from a built warehouse.

Usage: python scripts/report.py path/to/stays.duckdb schema
"""

import sys

import duckdb


def main(path: str, schema: str) -> None:
    with duckdb.connect(path, read_only=True) as con:
        rows = con.execute(
            f"select city, revenue from {schema}.city_revenue order by city"
        ).fetchall()
    for city, revenue in rows:
        print(f"{city}: {revenue}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
~~~~

file: `fixtures/stays/scripts/smoke_test.py`

~~~~python
"""Smoke test: is this warehouse file good enough to show people?

Usage: python scripts/smoke_test.py path/to/stays.duckdb
"""

import sys

import duckdb


def main(path: str) -> int:
    with duckdb.connect(path, read_only=True) as con:
        cities, revenue = con.execute(
            "select count(*), coalesce(sum(revenue), 0) from prod.city_revenue"
        ).fetchone()
    print(f"{cities} cities, revenue {revenue}")
    if cities == 0 or revenue <= 0:
        print("smoke test failed: city_revenue is empty")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
~~~~

file: `fixtures/stays/stays/__init__.py`

~~~~python
"""Helpers for the stays data repo."""
~~~~

file: `fixtures/stays/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name.lower(), name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/stays/tests/test_clean.py`

~~~~python
from stays.clean import clean_city, parse_price


def test_clean_city_fixes_typo():
    assert clean_city("Hanio") == "Hanoi"


def test_parse_price_reads_decimal_comma():
    assert parse_price("12,5") == 12.5
~~~~

file: `fixtures/stays/warehouse/dbt_project.yml`

~~~~yaml
name: stays
version: "1.0.0"
profile: stays

flags:
  send_anonymous_usage_stats: false

seeds:
  stays:
    raw_listings:
      +column_types:
        price_per_night: varchar

models:
  stays:
    staging:
      +materialized: view
    marts:
      +materialized: table
~~~~

file: `fixtures/stays/warehouse/models/marts/city_revenue.sql`

~~~~sql
select
    city,
    count(*) as paid_bookings,
    sum(amount) as revenue
from {{ ref('fct_bookings') }}
where status = 'paid'
group by city
~~~~

file: `fixtures/stays/warehouse/models/marts/fct_bookings.sql`

~~~~sql
select
    bookings.booking_id,
    bookings.user_id,
    bookings.listing_id,
    listings.city,
    bookings.status,
    bookings.created_at,
    bookings.nights,
    bookings.nights * listings.price_per_night as amount
from {{ ref('stg_bookings') }} as bookings
inner join {{ ref('stg_listings') }} as listings
    on bookings.listing_id = listings.listing_id
~~~~

file: `fixtures/stays/warehouse/models/marts/marts.yml`

~~~~yaml
models:
  - name: fct_bookings
    columns:
      - name: booking_id
        data_tests: [unique, not_null]
      - name: status
        data_tests:
          - accepted_values:
              arguments:
                values: [paid, pending, cancelled]
      - name: listing_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_listings')
                field: listing_id
  - name: city_revenue
    columns:
      - name: city
        data_tests: [unique, not_null]
~~~~

file: `fixtures/stays/warehouse/models/staging/staging.yml`

~~~~yaml
models:
  - name: stg_users
    columns:
      - name: user_id
        data_tests: [unique, not_null]
  - name: stg_listings
    columns:
      - name: listing_id
        data_tests: [unique, not_null]
      - name: city
        data_tests:
          - accepted_values:
              arguments:
                values: [Hanoi, Hoi An, Da Nang, Sa Pa]
  - name: stg_bookings
    columns:
      - name: booking_id
        data_tests: [unique, not_null]
~~~~

file: `fixtures/stays/warehouse/models/staging/stg_bookings.sql`

~~~~sql
select
    id as booking_id,
    user_id,
    listing_id,
    check_in,
    check_out,
    status,
    created_at,
    date_diff('day', check_in, check_out) as nights
from {{ ref('raw_bookings') }}
~~~~

file: `fixtures/stays/warehouse/models/staging/stg_listings.sql`

~~~~sql
select
    id as listing_id,
    name as listing_name,
    cast(replace(price_per_night, ',', '.') as decimal(10, 2)) as price_per_night,
    case when city = 'Hanio' then 'Hanoi' else city end as city
from {{ ref('raw_listings') }}
~~~~

file: `fixtures/stays/warehouse/models/staging/stg_users.sql`

~~~~sql
select
    id as user_id,
    email,
    created_at
from {{ ref('raw_users') }}
~~~~

file: `fixtures/stays/warehouse/profiles.yml`

~~~~yaml
stays:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: dev
      threads: 4
    ci:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: "{{ env_var('DBT_SCHEMA', 'ci') }}"
      threads: 4
    prod:
      type: duckdb
      path: "{{ env_var('STAYS_DB', 'stays.duckdb') }}"
      schema: prod
      threads: 4
~~~~

file: `fixtures/variants/api_workflow/.github/workflows/api.yml`

~~~~yaml
name: API
on: [push, pull_request]

permissions:
  contents: read

jobs:
  api:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - name: Check the API token
        if: github.event_name == 'push'
        env:
          BOOKING_API_TOKEN: ${{ secrets.BOOKING_API_TOKEN }}
        run: uv run python scripts/check_api.py

  slow:
    runs-on: ubuntu-latest
    steps:
      - run: echo "slow job ran"
~~~~

file: `fixtures/variants/bad_format/stays/extra.py`

~~~~python
def double( x ):
    return x*2
~~~~

file: `fixtures/variants/bad_python/stays/extra.py`

~~~~python
import os


def double(x):
    return x * 2
~~~~

file: `fixtures/variants/bad_sql/warehouse/models/marts/extra.sql`

~~~~sql
SELECT city, revenue from {{ ref('city_revenue') }}
~~~~

file: `fixtures/variants/bad_test/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name.lower(), name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip())
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/variants/bare_staging/warehouse/models/staging/staging.yml`

~~~~yaml
models:
  - name: stg_users
    columns:
      - name: user_id
        data_tests: [unique, not_null]
  - name: stg_listings
    columns:
      - name: listing_id
        data_tests: [unique, not_null]
      - name: city
        data_tests:
          - accepted_values:
              arguments:
                values: [Hanoi, Hoi An, Da Nang, Sa Pa]
~~~~

file: `fixtures/variants/break_mart/warehouse/models/marts/city_revenue.sql`

~~~~sql
select
    city,
    count(*) as paid_bookings,
    sum(nights) as paid_nights,
    sum(amount) as revenue
from {{ ref('fct_bookings') }}
where status = 'paid'
group by city, nights
~~~~

file: `fixtures/variants/bug_city_case/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name, name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/variants/bug_city_spaces/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = raw
    return CITY_FIXES.get(name.lower(), name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/variants/bug_city_title/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name.lower(), name)


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/variants/bug_counts_pending/stays/queries.py`

~~~~python
"""SQL that the weekly revenue mail uses."""

PAID_REVENUE = """
select city, sum(amount) as revenue
from bookings
where status in ('paid', 'pending')
group by city
order by city
"""
~~~~

file: `fixtures/variants/bug_max_not_sum/stays/queries.py`

~~~~python
"""SQL that the weekly revenue mail uses."""

PAID_REVENUE = """
select city, max(amount) as revenue
from bookings
where status = 'paid'
group by city
order by city
"""
~~~~

file: `fixtures/variants/bug_nights_plus_one/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name.lower(), name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days + 1
    if nights < 1:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/variants/bug_nights_same_day/stays/clean.py`

~~~~python
"""Clean raw values from the booking app and the city sheet."""

from datetime import date

CITY_FIXES = {"hanio": "Hanoi", "ha noi": "Hanoi", "danang": "Da Nang"}


def clean_city(raw: str) -> str:
    """Trim a city name and fix the known typos."""
    name = " ".join(raw.split())
    return CITY_FIXES.get(name.lower(), name.title())


def parse_price(raw: str) -> float:
    """Turn a price such as "12.5" or "12,5" into a number."""
    price = float(raw.strip().replace(",", "."))
    if price < 0:
        raise ValueError(f"price cannot be negative: {raw}")
    return price


def count_nights(check_in: date, check_out: date) -> int:
    """Count the nights between two dates. Check-out must be later."""
    nights = (check_out - check_in).days
    if nights < 0:
        raise ValueError("check_out must be after check_in")
    return nights
~~~~

file: `fixtures/variants/change_kit/change/city_revenue.sql`

~~~~sql
select
    city,
    count(*) as paid_bookings,
    sum(nights) as paid_nights,
    sum(amount) as revenue
from {{ ref('fct_bookings') }}
where status = 'paid'
group by city
~~~~

file: `fixtures/variants/change_mart/warehouse/models/marts/city_revenue.sql`

~~~~sql
select
    city,
    count(*) as paid_bookings,
    sum(nights) as paid_nights,
    sum(amount) as revenue
from {{ ref('fct_bookings') }}
where status = 'paid'
group by city
~~~~

file: `fixtures/variants/deploy_kit/scripts/deploy.sh`

~~~~bash
set -euo pipefail

release="$DEPLOY_DIR/releases/$VERSION"
new="$DEPLOY_DIR/releases/.new"
rm -rf "$new"
mkdir -p "$new"

cd warehouse
STAYS_DB="$new/stays.duckdb" dbt build --target prod
cd ..

python scripts/smoke_test.py "$new/stays.duckdb"
mkdir -p "$release"
mv "$new/stays.duckdb" "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
~~~~

file: `fixtures/variants/gated_ci/.github/workflows/ci.yml`

~~~~yaml
name: CI
on: pull_request

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest

  ci-ok:
    needs: [lint, test]
    if: always()
    runs-on: ubuntu-latest
    steps:
      - run: |
          test "${{ needs.lint.result }}" = success
          test "${{ needs.test.result }}" = success
~~~~

file: `fixtures/variants/lint_probe/stays/probe.py`

~~~~python
import sys
import os
from typing import List


def rooms(names: List[str] = []) -> int:
    return len(names) + len(os.sep) + len(sys.argv)
~~~~

file: `fixtures/variants/local_hooks/.pre-commit-config.yaml`

~~~~yaml
repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --force-exclude
        language: unsupported
        types: [python]
~~~~

file: `fixtures/variants/long_test/tests/test_long.py`

~~~~python
def test_long_line():
    assert "a very long line that describes a booking in Hoi An with breakfast, two bikes and a late check-out" != ""
~~~~

file: `fixtures/variants/messy_analysis/warehouse/analyses/scratch.sql`

~~~~sql
SELECT * from {{ ref('city_revenue') }}
~~~~

file: `fixtures/variants/queries/stays/queries.py`

~~~~python
"""SQL that the weekly revenue mail uses."""

PAID_REVENUE = """
select city, sum(amount) as revenue
from bookings
where status = 'paid'
group by city
order by city
"""
~~~~

file: `fixtures/variants/revenue_tests/tests/test_revenue.py`

~~~~python
from stays.revenue import add_booking, average_price


def test_average_price_skips_missing():
    assert average_price([10.0, None, 20.0]) == 15.0


def test_average_price_of_nothing_is_zero():
    assert average_price([None]) == 0.0


def test_each_call_starts_a_new_list():
    add_booking(1)
    assert add_booking(2) == [2]


def test_the_callers_own_list_grows():
    bookings = []
    add_booking(1, bookings)
    assert bookings == [1]
~~~~

file: `fixtures/variants/slow_tests/tests/test_slow.py`

~~~~python
import pytest


@pytest.mark.slow
def test_reads_every_booking():
    with open("warehouse/seeds/raw_bookings.csv") as f:
        assert len(f.readlines()) == 401
~~~~

file: `fixtures/variants/typo_marker/tests/test_typo.py`

~~~~python
import pytest


@pytest.mark.slwo
def test_with_a_typo_in_the_marker():
    assert True
~~~~

file: `fixtures/variants/unreleased/CHANGELOG.md`

~~~~markdown
# Changelog

## Unreleased

- Add the `monthly_revenue` model. Nothing changes in the tables you already use.
- Build the warehouse in half the time.

## 1.3.0

- Add the `city_revenue` model.

## 1.2.1

- Fix the `Hanio` typo in listing cities.
~~~~
