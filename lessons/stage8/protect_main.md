# Make the checks count

## A red check is only advice

Your workflow turns a pull request red. GitHub still shows the merge button. Anybody with write access can merge the change, or push to `main` with no pull request at all.

A **ruleset** is a list of rules that GitHub enforces on branches or tags. A ruleset on `main` turns the advice into a gate.

Rulesets work in public repositories on every plan. A private repository needs GitHub Pro, Team or Enterprise Cloud (GitHub's documentation, checked 2026-12-22).

## The rules that matter here

| Rule type | What it does |
|---|---|
| `pull_request` | Changes reach the branch only through a pull request |
| `required_status_checks` | The named checks must be green before the merge |
| `non_fast_forward` | Blocks a force push, which rewrites history |
| `deletion` | Blocks deleting the branch |

GitHub reads rulesets as JSON. This course writes the same keys in YAML, because YAML allows comments.

## A ruleset, key by key

This example is for another project. The next exercise needs other values.

```yaml
name: protect-release
target: branch                    # or tag
enforcement: active               # disabled means: saved, but not enforced
conditions:
  ref_name:
    include: ["refs/heads/release/*"]   # which branches
    exclude: []
rules:
  - type: deletion
  - type: non_fast_forward
  - type: pull_request
    parameters:
      required_approving_review_count: 2
      dismiss_stale_reviews_on_push: false
      require_code_owner_review: true
      require_last_push_approval: false
      required_review_thread_resolution: true
  - type: required_status_checks
    parameters:
      strict_required_status_checks_policy: false
      required_status_checks:
        - context: build
```

- `include` takes branch patterns. `~DEFAULT_BRANCH` is a special value: the repository's default branch, here `main`.
- `required_approving_review_count` is the number of approvals. You cannot approve your own pull request. If you work alone and require one approval, you cannot merge.
- `dismiss_stale_reviews_on_push` removes approvals when new commits arrive. The reviewer approved the old code, not the new code.
- The other three pull request settings ask for a code owner's review, an approval from somebody other than the last pusher, and resolved comment threads.
- `context` is the name of one check.

![main drawn as a castle whose gate has four locks, deletion, non_fast_forward, pull_request and required_status_checks, and a pull request holding two keys, one approval and a green ci-ok.](../../images/stage8/protect_main/castle.png)

## Check names

A required check is matched by its **name**, as text.

- A job's check is named by the job's `name`. A job with no `name` uses its id, the key under `jobs:`.
- A matrix job has one check for each version, such as `test (3.12)` and `test (3.13)`. Add a version and the list in the ruleset is out of date.
- The workflow's name is not part of the check name. Two workflows with a job called `test` are easy to confuse. Keep job names unique.

Copy the exact name from the checks list of a pull request.

## Strict checks

`strict_required_status_checks_policy: true` means the branch must contain the latest `main` before you can merge it.

Without it, two pull requests can each be green alone and break `main` together. One renames a column. The other adds a query that uses the old name. The price: after somebody else merges, you update your branch and the checks run again.

## Skipped is not the same as missing

| What happened | What GitHub reports | The pull request |
|---|---|---|
| A job was skipped by `if:` | success | can be merged |
| A workflow was skipped by a path filter | nothing, the check stays pending | is blocked |

So a required check must not come from a workflow with a `paths:` filter. A change outside those paths waits forever.

## One gate job

Do not require every job by name. Add one job that needs all the others, and require only that one.

```yaml
  ci-ok:
    needs: [lint, test]
    if: always()
    runs-on: ubuntu-latest
    steps:
      - run: |
          test "${{ needs.lint.result }}" = success
          test "${{ needs.test.result }}" = success
```

- `needs` waits for both jobs.
- `if: always()` runs this job also when a needed job failed. Without it, a failed `lint` makes `ci-ok` **skipped**, and skipped counts as success. The gate would open exactly when it should stay shut.
- `needs.lint.result` is `success`, `failure`, `cancelled` or `skipped`.
- `test A = B` ends with exit code 0 when the texts are equal and 1 when they differ. GitHub stops a step at the first failing line.

You can see the two exit codes in any terminal:

```bash
test failure = success; echo $?
test success = success; echo $?
```

```
1
0
```

A new job is not covered until you add it to `needs` and add its `test` line.

## Where to set it

In the repository on GitHub (from GitHub's documentation, checked 2026-12-22):

1. **Settings**, then **Rulesets** in the left sidebar.
2. **New ruleset**, then **New branch ruleset**.
3. Fill in the form, then **Create**.

| YAML key | On the screen |
|---|---|
| `name` | Ruleset name |
| `enforcement` | Enforcement status: Active or Disabled |
| `conditions.ref_name` | Target branches, Add a target |
| `deletion` | Restrict deletions |
| `non_fast_forward` | Block force pushes |
| `pull_request` | Require a pull request before merging |
| `required_approving_review_count` | Required approvals |
| `dismiss_stale_reviews_on_push` | Dismiss stale pull request approvals when new commits are pushed |
| `required_status_checks` | Require status checks to pass before merging |
| `strict_required_status_checks_policy` | Require branches to be up to date before merging |

**New ruleset** also has **Import a ruleset**, which reads a JSON file. This course does not test importing a hand-written file, so use the form.

## See the workflow you will protect

From the course folder:

```bash
uv run cicd-lab main_ruleset
cd playground/main_ruleset
cat .github/workflows/ci.yml
```

It has three jobs: `lint`, `test` and the gate `ci-ok`. Your ruleset file is `ruleset.yml` in the same folder.

## Common mistakes

- **Leaving `enforcement: disabled`.** The ruleset is saved and does nothing.
- **An empty `include`.** The ruleset matches no branch.
- **Requiring the workflow's name.** GitHub waits for a check that never comes.
- **A gate job without `if: always()`.** It is skipped when it matters, and passes.

Press `n` and do the exercise.
