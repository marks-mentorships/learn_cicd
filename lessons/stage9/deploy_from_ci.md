# Let CI do the deploy

You can deploy from your laptop. Then production holds whatever was on your laptop that day. Let a workflow do it: it takes the code from `main`, after the checks, the same way each time.

## After the checks, on main only

```yaml
  deploy:
    needs: check
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
```

- `needs: check` makes `deploy` wait. If `check` fails, `deploy` is skipped.
- `if:` runs the job only for the branch `main`. `github.ref` is the full name, `refs/heads/main`.

`push: branches: [main]` under `on:` is not enough. A workflow with `workflow_dispatch` can be started by hand on any branch.

Do not put `if: always()` on a deploy job. It would deploy code that failed its checks.

## `environment: production`

```yaml
    environment: production
```

An **environment** is a named place in the repo settings for the things a deploy needs:

- its own secrets, which only jobs that name the environment can read
- an approval step: the job waits until a chosen person clicks approve

What you get depends on the plan (GitHub documentation, checked December 2026):

- On Free, Pro and Team plans, required reviewers work in public repos only.
- On Free, environment secrets work in public repos only.

## One deploy at a time

```yaml
    concurrency:
      group: deploy-production
      cancel-in-progress: false
```

Jobs with the same `group` name never run at the same time. `cancel-in-progress: false` lets the running deploy finish. A deploy that is cut off halfway is the thing to avoid.

### Worked example: two merges, one minute apart

This is a timeline to read, not the output of a run. A deploy here takes 3 minutes.

Without a concurrency group:

```
10:00  merge A   deploy A starts
10:01  merge B   deploy B starts     both write to production
10:03            deploy A ends
10:04            deploy B ends
```

With the group:

```
10:00  merge A   deploy A starts
10:01  merge B   deploy B waits
10:03            deploy A ends, deploy B starts
10:06            deploy B ends
```

By default only one run can wait in a group. A newer one replaces it, and the older waiting run is cancelled. So with merges A, B and C in quick succession, B may never deploy. C holds the changes of B, so nothing is lost. GitHub also has `queue: max` to keep more runs waiting. It does not promise the order in which they start (documentation checked December 2026).

## Where the files go

In this course `site/` stands in for production. It is a folder on the runner, and it disappears with the runner. In a real job, `DEPLOY_DIR` points at storage that outlives the runner, or the deploy writes to the production schema of a warehouse.

The version comes from `pyproject.toml` of the practice repo. In a lab folder, for example `playground/deploy_job`:

```bash
uv version --short
```

```
1.3.0
```

A merge that does not change the version deploys the same number again. On storage that lasts, that replaces the file of the live release. The script of the last lesson does it safely, but you can no longer go back to the file from before.

## Keep the state of this deploy

```yaml
      - uses: actions/upload-artifact@v7
        with:
          name: prod-state
          path: prod-state/
          if-no-files-found: error
```

The deploy step copies `manifest.json` and `stays.duckdb` into `prod-state/`. The slim job from Stage 7 downloads this artifact, so it knows what production looks like. `if-no-files-found: error` turns a missing folder into a red job. Without it you get only a warning.

## The gate job `ci-ok`

A branch rule should require one check, not a list that changes with every new job. So `ci.yml` ends with a gate:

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

- `if: always()` makes the job run even when a job it needs failed. Without it, `ci-ok` is skipped, and GitHub counts a skipped job as success.
- `needs.<job>.result` is `success`, `failure`, `cancelled` or `skipped`.
- `test` exits with 1 when the two words differ. The step stops at the first line that fails.

You can try the logic in your terminal. Here the second job was skipped:

```bash
bash -e -c 'test success = success; test skipped = success'; echo $?
```

```
1
```

## The whole path

![The path from git commit through the pull request, the ci-ok gate, the merge and the deploy to the live release 1.4.0, with the file that controls each step written below it.](../../images/stage9/deploy_from_ci/whole_path.png)

1. An commits. The pre-commit hooks run.
2. An opens a pull request. `ci.yml` runs lint, test and the warehouse build.
3. `ci-ok` turns green only if all of them did.
4. The branch rule lets An merge.
5. The merge to `main` starts `deploy.yml`.
6. The deploy builds aside, runs the smoke test and moves `current`.
7. A version tag starts the release from Stage 8.

This is the **pipeline**: every part you built, in one line from a commit to the people who read the data.

## What to learn next

- The same moves in a cloud warehouse: build in a new schema, test it, then swap the names. The [Snowflake course](https://github.com/marks-mentorships/learn_snowflake) is a place to start with one.
- An orchestrator, which runs the data loads on a schedule. CI/CD ships the code that it runs.
- Monitoring: a check on production itself, every day, not only at deploy time.
- The capstone of this series, where you put the tools together. See [marks-mentorships on GitHub](https://github.com/marks-mentorships).

## Common mistakes

- No `needs`, so the deploy runs at the same time as the checks.
- `cancel-in-progress: true` on a deploy.
- A gate job without `if: always()`.
- A gate job that only prints a message. It cannot fail.

Press `n` and do the exercise.
