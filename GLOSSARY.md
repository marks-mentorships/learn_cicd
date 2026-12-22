# Glossary

Words used in this course. The words every course shares (stage, item, lesson, exercise) are in the [engine glossary](https://github.com/marks-mentorships/learn_engine/blob/main/GLOSSARY.md).

## Checks

**Check**:
Anything that ends green or red, such as a linter, a test or a job in a pull request.
_Avoid_: Validation

**Exit code**:
The number a command leaves behind when it ends. 0 means success, and any other number means failure.

**CI (continuous integration)**:
Running the same checks on every change, on a clean machine, before the change is merged.

**CD (continuous delivery or deployment)**:
Bringing a checked change to its users with an automated process.

**Linter**:
A tool that reads code without running it and reports likely mistakes and style problems. ruff does this for Python, sqlfluff for SQL.

**Formatter**:
A tool that rewrites the layout of code, such as spaces and line breaks, without changing what the code does.

**Templater**:
The part of sqlfluff that turns Jinja into plain SQL before the rules read it.

**Pre-commit hook**:
A check that git runs on your computer before it creates a commit. If the check fails, there is no commit.

**Unit test**:
A test that calls a small piece of code with known input and compares the result with the expected value.

**Parametrized test**:
One test function that pytest runs once for each row in a list of cases.

**Marker**:
A label on a pytest test, such as `slow`. You can select or leave out tests by marker.

## GitHub Actions

**Workflow**:
A YAML file in `.github/workflows/` that says what to run and when.
_Avoid_: Pipeline, script

**Run**:
One execution of a workflow.

**Trigger**:
An event under `on:` that starts a workflow, such as a push, a pull request or a time.
_Avoid_: Hook

**Job**:
A group of steps that run on one runner. Jobs run at the same time unless `needs:` puts them in order.

**Step**:
One part of a job: a command (`run:`) or an action (`uses:`).

**Action**:
A ready-made step from another repo, used with `uses:`, such as `actions/checkout`.

**Runner**:
The machine that runs a job. On GitHub's own runners, every job starts on a new one.

**Matrix**:
A list of values that turns one job into several, for example one for each Python version.

**Cache**:
Files that a workflow keeps between runs to save time. A job must still work when the cache is empty.

**Secret**:
A private value stored in GitHub's settings. A workflow reads it by name, and GitHub hides it in the logs.

**Artifact**:
A file that a run uploads. Later jobs and people can download it.

**Job output**:
A small text value that one job passes to another through `$GITHUB_OUTPUT` and `outputs:`.

**Permissions**:
What the workflow's own token (`GITHUB_TOKEN`) may do in the repo.

**actionlint**:
A linter for workflow files.

**act**:
A tool that runs workflows on your own computer, in Docker.

## dbt in CI

**Model**:
A SQL file in a dbt project. dbt turns it into a table or a view.

**Target**:
A named connection in `profiles.yml`, such as `dev`, `ci` or `prod`. It decides where dbt writes.

**Data test**:
A dbt test that looks for bad rows in a table. With the default settings, one bad row makes it fail.

**Manifest**:
The file `target/manifest.json`, where dbt describes every model of the project.

**Slim CI**:
Building only the changed models and what comes after them. dbt finds the changes by comparing with a saved manifest.

**Defer**:
Reading a model that you did not build from another place, usually production.

## Releases and deploys

**Ruleset**:
Rules in GitHub that protect a branch, for example that a pull request needs an approval.

**Required check**:
A check that must be green before GitHub allows the merge.

**Gate job**:
One last job, here `ci-ok`, that is green only when all the others succeeded. The ruleset requires only this one.

**Semantic version**:
A version number with three parts, `major.minor.patch`. The part that goes up says how big the change is for users.

**Tag**:
A fixed name for one commit, such as `v1.3.0`.

**Release**:
A published version: a tag with notes for the people who use it.

**Deploy**:
Putting a version in the place where its users read it.

**Smoke test**:
A few fast checks on a new build that show whether it works at all.

**Rollback**:
Going back to the last version that worked.

**Environment**:
A named place to deploy to, such as `production`, with its own rules and secrets in GitHub.

**Concurrency group**:
A name shared by jobs or runs that must not run at the same time.
