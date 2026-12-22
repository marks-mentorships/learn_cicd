# Why data repos need automated checks

## A Friday rename

An is the analyst at a small homestay booking app in Hanoi. On Friday she renames the column `status` to `booking_status` in one model. A **model** is a SQL file that dbt, a tool for building tables, turns into a table or a view.

Another model, `fct_bookings`, still asks for `status`. Nobody runs it on Friday. The tables are rebuilt every Monday morning. On Monday the build reaches `fct_bookings` and stops:

```
[ERROR]: in model fct_bookings (models/marts/fct_bookings.sql)
  Runtime Error in model fct_bookings (models/marts/fct_bookings.sql)
  Binder Error: Values list "bookings" does not have a column named "status"
...
Done. PASS=13 WARN=0 ERROR=1 SKIP=7 NO-OP=0 REUSED=0 TOTAL=21
```

The revenue table comes after `fct_bookings`, so dbt skips it. The table is still there, with the numbers from the last good build. It looks fine and it is out of date. Linh, the founder, reads it.

## CI: the same checks, on every change

A **check** is a command that ends green (passed) or red (failed).

**CI** (continuous integration) means that checks run on every change, before the change joins `main`:

- **Every change.** Nobody has to remember to run them.
- **The same checks.** An, Tuan and every new person get the same rules.
- **A clean machine.** GitHub runs them on a new computer. A file that exists only on An's laptop cannot help the change pass.

With CI, An's pull request turns red on Friday, while the mistake is still on her branch.

A red check does not block the merge button by itself. That is a repo setting (checked in GitHub's documentation on 2026-12-22). You learn it in Stage 8.

## CD: getting a checked change to users

**CD** (continuous delivery or continuous deployment) is the step that puts a checked change in front of users. To **deploy** is to do that step. Here it means: build the real tables that people read.

With continuous delivery a person decides when to deploy. With continuous deployment a passing change deploys by itself.

CI asks "is this change good?". CD asks "how does it reach users safely?".

![A change goes from a laptop to a pull request, to main and to production. A gate stands at each step, and dbt build in CI stops the typo Hanio.](../../images/stage0/welcome/change_path.png)

## Four kinds of check in a data repo

| Kind | The question it asks | Tool in this course | A mistake it catches |
|---|---|---|---|
| Style | Is the code clean and readable? | ruff (Python), sqlfluff (SQL) | An import that nothing uses |
| Unit test | Does this function give the right answer? | pytest | A price `12,5` that is read wrong |
| Data test | Is the data itself right? | `dbt build` | A city spelled `Hanio` |
| Workflow check | Is the file that runs the checks valid? | actionlint | A job that needs a job that does not exist |

A **workflow** is the file that tells GitHub which checks to run and when.

## Example: the city that does not exist

The city sheet has a typo: listing 4 is in `Hanio`. The practice repo normally corrects it in the model `stg_listings`. Suppose that correction is missing and nothing checks the data. The revenue table gets a fifth city:

```
| city    | paid_bookings | revenue |
| ------- | ------------- | ------- |
| Hoi An  |            72 | 6,507.5 |
| Da Nang |            67 | 6,849.5 |
| Sa Pa   |            72 | 8,268.0 |
| Hanoi   |            61 | 4,215.0 |
| Hanio   |            11 |   588.0 |
```

Nothing crashed. Hanoi is just 588 lower than it should be.

The repo has a data test named `accepted_values`: the column `city` may only hold `Hanoi`, `Hoi An`, `Da Nang` or `Sa Pa`. `dbt build` runs that test and fails:

```
7 of 21 FAIL 1 accepted_values_stg_listings_city__Hanoi__Hoi_An__Da_Nang__Sa_Pa  [FAIL 1 in 0.17s]
...
14 of 21 SKIP relation dev.fct_bookings ........................................ [SKIP]
...
19 of 21 SKIP relation dev.city_revenue ........................................ [SKIP]
...
Done. PASS=12 WARN=0 ERROR=1 SKIP=8 NO-OP=0 REUSED=0 TOTAL=21
```

`FAIL 1` means the test found one bad value. dbt then skips the tables built on top of it. In CI, this run turns the pull request red.

## What this course covers

You add checks to one small repo: linters, pre-commit hooks, tests, GitHub Actions workflows, `dbt build`, releases and a deploy.

You do **not** need a GitHub account for the exercises. You push nothing. Every check runs on your computer.

The course does not teach git, SQL, Python or Docker again.

## Common mistakes

- **"CI is a website."** CI is the habit of running checks on every change. GitHub Actions is one tool that runs them.
- **"CI and CD are the same thing."** CI checks a change. CD gets it to users.
- **"The build did not crash, so the data is right."** The `Hanio` table above did not crash. Only a data test noticed.

Press `n` to move on.
