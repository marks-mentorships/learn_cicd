# The parts of a workflow file

So far you ran the checks on your own computer. A **workflow** is a YAML file that tells GitHub to run them for you. It lives in `.github/workflows/`, one file per workflow. The file name ends in `.yml` or `.yaml`.

## Event, workflow, job, step

![The workflow file holds on and jobs, the job check holds runs-on and a numbered list of steps, and the empty runner fills up step by step.](../../images/stage4/workflow_anatomy/nested_boxes.png)

- An **event** is something that happens in the repo, such as a push or a pull request. `on:` lists the events that start the workflow.
- A **workflow** is the whole file.
- A **job** is a named group of steps under `jobs:`. Each job gets its own machine.
- A **step** is one thing to do. The steps of a job run from top to bottom.
- A **runner** is the machine that runs a job. `runs-on: ubuntu-latest` asks GitHub for a Linux one.

One start of a workflow is a **run**.

## `uses:` and `run:`

A step does one of two things.

- `uses:` runs an **action**: a program somebody published, such as `actions/checkout`.
- `run:` runs shell commands, the same ones you type in a terminal.

A step has one `run:` key only. To run two commands in one step, use `|`. Each line below it is one command:

```yaml
      - name: Show the versions
        run: |
          uv --version
          uv run ruff --version
```

`name:` is optional. It is the label of the step in the log.

## The runner starts empty

A new runner does not have your repo, your virtual environment or your packages. So a job does three things in this order:

1. **Checkout.** `actions/checkout` copies your repo onto the runner.
2. **Install.** `astral-sh/setup-uv` installs uv. Then `uv sync --locked` installs the packages.
3. **Check.** Your commands run.

## `uv sync --locked`

`uv.lock` records the exact version of every package. `uv sync --locked` installs those versions. If `pyproject.toml` changed and `uv.lock` did not, the command fails and does not update the lock file. Here a package was added to `pyproject.toml` and `uv lock` was not run:

```text
$ uv sync --locked
Resolved 86 packages in 386ms
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.

hint: To update the lockfile, run `uv lock`.
```

The fix is to run `uv lock` on your computer and commit `uv.lock`.

## Action versions

The part after `@` says which version of the action you want.

- `actions/checkout@v7` follows major version 7. The publisher moves the `v7` tag to each new 7.x release.
- `astral-sh/setup-uv@v10.4.2` is one release. setup-uv publishes no `v10` tag, so you write the full number.

## Events, jobs and variables

This small file shows three more things you need:

```yaml
name: Demo
on:
  push:
    branches: [main]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - run: echo "lint"

  report:
    needs: lint
    runs-on: ubuntu-latest
    env:
      BRANCH: ${{ github.head_ref }}
    steps:
      - run: echo "branch is $BRANCH"
```

- `push:` with `branches: [main]` starts the workflow for pushes to `main` only. The next lesson has more filters.
- Jobs run at the same time unless you say otherwise. `needs: lint` makes `report` wait for `lint` to succeed. The name after `needs:` must be a job id in the same file.
- `env:` sets environment variables for the job.
- `${{ }}` holds an **expression**. GitHub fills it in before the step runs. In a pull request, `github.head_ref` is the name of the branch you want to merge. For a push it is empty.

## Worked example

This `ci.yml` for the stays repo has seven steps. It is not the answer to the exercise.

```yaml
name: CI
on: pull_request

jobs:
  check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .
      - run: uv run sqlfluff lint warehouse/models
      - run: uv run pytest
      - run: uv run dbt build
        working-directory: warehouse
```

`working-directory:` runs that step inside a folder. **dbt build** creates the tables of the warehouse and runs its tests.

The first two steps are actions, so there is nothing to type on your computer. You can run the other five yourself in a copy of the repo:

```bash
uv run cicd-lab first_workflow
cd playground/first_workflow
```

Then type the commands from the table. Run `dbt build` inside the `warehouse` folder (`cd warehouse` first). Here is one line of each output. Your times will differ.

| Step | One line of the output |
|---|---|
| `uv sync --locked` | `Installed 81 packages in 299ms` |
| `uv run ruff check .` | `All checks passed!` |
| `uv run sqlfluff lint warehouse/models` | `All Finished!` |
| `uv run pytest` | `2 passed in 0.02s` |
| `uv run dbt build` | `Done. PASS=21 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=21` |

## Check a workflow before you push

`actionlint` reads your workflow files and reports mistakes. It does not run them. When it finds nothing, it prints nothing.

In a lab folder of this course one of its messages looks like this:

```text
.github/workflows/ci.yml:23:5: unexpected key "runs_on" for "job" section. expected one of "concurrency", ... [syntax-check]
   |
23 |     runs_on: ubuntu-latest
   |     ^~~~~~~~
```

Read it from left to right: file, line 23, column 5, the message, and in brackets the rule that found it. The `^` marks the spot. The list of allowed keys is cut here.

actionlint does not know every input of the newest action versions, so a typo under `with:` can slip through.

## How this course checks your workflow

The course does not use GitHub. When you press `v`, it runs actionlint and then a small local runner. The runner starts each job in an empty folder. `actions/checkout` copies the practice repo into it, `run:` steps run in bash with the flags GitHub uses, and `setup-uv` turns on the `uv` that you already have. Without that step `uv` is not found, and a bare `ruff` or `pytest` without `uv run` is not found either, as on GitHub. It knows only what this course uses. A real GitHub runner does more.

## Common mistakes

- No checkout step. `uv sync --locked` then has no `pyproject.toml` to read.
- `runs_on` instead of `runs-on`, or `pull_requests` instead of `pull_request`.
- Two `run:` keys in one step. Use `run: |`.
- Writing `@v10` for setup-uv. That tag does not exist.

Press `n` and do the exercise.
