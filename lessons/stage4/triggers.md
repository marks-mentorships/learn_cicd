# Choose when a workflow runs

A workflow that runs for every change wastes time. **Filters** under `on:` say which events count. The GitHub behaviour on this page was checked in its documentation on 22 December 2026.

## `push` and `pull_request` read `branches` differently

```yaml
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
```

- Under `push`, `branches` is the branch you pushed to.
- Under `pull_request`, `branches` is the **base branch**: the branch you want to merge into. The name of your own branch does not matter.

So this file starts for a push to `main`, and for a pull request from any branch into `main`. A push to `fix-typo` starts nothing.

Without `types:`, `pull_request` starts when a pull request is opened or reopened, and when new commits reach it. It does not start while the pull request has a merge conflict.

## `paths`: only when certain files change

`paths:` is a list of patterns. The workflow starts if at least one changed file matches.

| Pattern | Matches |
|---|---|
| `stays/*.py` | `stays/clean.py`, not files in folders below `stays/` |
| `stays/**` | every file under `stays/`, at any depth |
| `"**.py"` | every `.py` file in the repo |
| `"!stays/**/*.md"` | takes `.md` files under `stays/` out again |

`*` stops at a slash. `**` does not.

A pattern that starts with `!` removes files that an earlier pattern let in. **Order matters.** A `!` line above the line that lets the file in does nothing, because the later match adds it back. Put quotes around a pattern that starts with `!` or `*`. YAML gives both characters its own meaning, and without quotes the file does not load.

## Filters combine

`branches` and `paths` on the same event must **both** match.

![The changed files of a pull request fall through two sieves, branches and then paths, and only the model file comes out at the bottom to start the workflow.](../../images/stage4/triggers/two_sieves.png)

## Worked example

`python.yml` tests the Python code:

```yaml
on:
  pull_request:
    branches: [main]
    paths:
      - "stays/**"
      - "tests/**"
      - "!stays/**/*.md"
```

`warehouse.yml` has the same shape for the folder `warehouse/`, also without its `.md` files. Here are three pull requests into `main`:

| Pull request changes | `python.yml` | `warehouse.yml` |
|---|---|---|
| `warehouse/models/marts/city_revenue.sql` | does not start | starts |
| `warehouse/README.md` | does not start | does not start |
| `stays/clean.py` | starts | does not start |

## `schedule`: run at a time

```yaml
on:
  schedule:
    - cron: "30 1 * * 1"
```

The five fields of **cron** are minute, hour, day of month, month and day of week. This one means 01:30 every Monday.

Times are in **UTC** unless you add a `timezone:` line next to `cron:`, such as `timezone: "Asia/Ho_Chi_Minh"`. Hanoi is 7 hours ahead of UTC. So 01:30 UTC on Monday is 08:30 on Monday in Hanoi.

Three more facts:

- A scheduled workflow runs only from the default branch.
- A run can start late when GitHub is busy.
- In a public repo, GitHub switches schedules off after 60 days without activity.

## `workflow_dispatch`: a button

```yaml
on:
  workflow_dispatch:
```

Nothing follows the colon. GitHub then shows a **Run workflow** button on the Actions tab. The file must be on the default branch for the button to appear.

## The trap: a required check that stays Pending

A **required check** is a check that must be green before a pull request can merge. You set this up in a later stage.

If a path or branch filter skips a whole workflow, its checks do not turn green. They stay at **Pending**. If such a check is required, the pull request cannot merge. So do not put a path filter on a workflow whose check is required.

A job that is skipped by `if:` is different: it counts as success.

## Common mistakes

- Reading `pull_request: branches` as the name of your branch. It is the base branch.
- A `!` pattern before the pattern that lets the files in.
- A `!` pattern without quotes.
- Writing the cron time in Hanoi time without `timezone:`.

Press `n` and do the exercise.
