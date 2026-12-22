# Caches, secrets and artifacts

Every job starts on an empty machine. This page shows how to keep things between jobs and runs, and how to hand a password to one step.

## Cache or artifact

- A **cache** holds files you could download or build again. It only saves time. It may be gone tomorrow.
- An **artifact** holds files a run produced and you want to keep, such as a report or a database file.

![A cache shelf labelled with a key, which may be empty tomorrow. An artifact shelf labelled with the run number. A locked box of secrets with one wire to one step.](../../images/stage5/cache_secrets_artifacts/shelves.png)

## Cache keys

A cache is stored under a **key**, a name you choose. The next run asks for the same key.

```yaml
      - uses: actions/cache@v6
        with:
          path: ~/.cache/some-tool
          key: some-tool-${{ runner.os }}-${{ hashFiles('some-lock-file') }}
          restore-keys: some-tool-${{ runner.os }}-
```

- `path` is the folder to keep.
- `runner.os` is `Linux`, `macOS` or `Windows`. Files built on one system often fail on another.
- `hashFiles(...)` is a fingerprint of the file that decides what goes in the folder. A changed file gives a new key.
- `restore-keys` is a fallback: the start of a key. If the exact key is missing, the newest cache that starts with it is restored.

After a miss, the action saves the folder under the new key at the end of a successful job.

GitHub removes a cache that nobody has used for 7 days, and limits the cache of a repository (10 GB by default). Do not put secrets in a cache. (Dependency caching docs, checked December 2026.)

### What a new key looks like

`pre-commit` keeps the tools its hooks need in `~/.cache/pre-commit`, so its key uses `.pre-commit-config.yaml`. The key for the config of the lab repo, and the key after adding a `ruff-format` hook to it:

```
pre-commit-Linux-9b24041d61e86c618fba7d7fcf1df663685aa01a7feb717559bb155e672ce800
pre-commit-Linux-06ff5ca65fc5c41e1a153313a8b95384c5c642534dfa621cad242d76cb4f7c32
```

These were computed on a Mac with the method of GitHub's runner code (a SHA-256 of each file's SHA-256), with `Linux` written in by hand. `shasum` on the file gives a different value. The offline runner does not compute it at all: it puts zeros there and does not cache anything.

The hooks in the lab repo are **local** (`repo: local`): they use tools that are already installed, so there is little to cache. The cache pays off with hooks that come from other repos, which pre-commit has to download and install.

setup-uv already caches uv's downloads on GitHub's own runners (its `enable-cache` input is `auto`, checked December 2026). Do not add a second cache for them.

## Artifacts: from one job to the next

One job uploads, a later job downloads.

```yaml
jobs:
  make:
    runs-on: ubuntu-latest
    steps:
      - run: echo "42 bookings" > summary.txt
      - uses: actions/upload-artifact@v7
        with:
          name: summary
          path: summary.txt
          if-no-files-found: error
  read:
    needs: make
    runs-on: ubuntu-latest
    steps:
      - uses: actions/download-artifact@v8
        with:
          name: summary
      - run: cat summary.txt
```

- `name` must be the same in both steps.
- `needs` makes sure the upload has finished.
- `if-no-files-found: error` fails the step when there is nothing to upload. The default is `warn`, so the job stays green.
- An artifact with one file holds the file without its folder. `path` in the download says where to put it.

GitHub keeps artifacts for 90 days by default. (upload-artifact README, checked December 2026.)

Without the artifact, the second job has no file. This is what the offline runner printed when a job read a DuckDB file that another job had built (path shortened):

```
_duckdb.IOException: IO Error: Cannot open database ".../warehouse/stays.duckdb" in read-only mode: database does not exist
```

## Secrets

A **secret** is a value saved in the repository on GitHub: **Settings**, **Secrets and variables**, **Actions**. The workflow file holds only its name.

```yaml
      - name: Send the report
        env:
          MAIL_PASSWORD: ${{ secrets.MAIL_PASSWORD }}
        run: uv run python send.py
```

- `secrets.MAIL_PASSWORD` reads the value.
- `env` on the **step** gives it to that step only. `env` at the top of the file or on a job gives it to every step there, including third-party actions.
- GitHub replaces the value with `***` in logs. This is not guaranteed if your code changes the value first, for example by encoding it. Never print secrets.
- A workflow run started by a pull request from a **fork** (somebody else's copy of the repo) gets no secrets, except `GITHUB_TOKEN`. A step that needs one should run on `push` only:

```yaml
        if: github.event_name == 'push'
```

A token that was ever committed stays in the git history. Cancel it and make a new one.

## `permissions`

Every run gets a token, `GITHUB_TOKEN`, to talk to GitHub. `permissions` limits what it may do.

```yaml
permissions:
  contents: read
```

This lets the run read the code. Once you list any permission, every one you leave out is set to `none`. (Workflow syntax docs, checked December 2026.)

## Pin third-party actions

A tag such as `v10.4.2` can be moved to other code by whoever controls the action. A full commit SHA cannot. When a workflow handles secrets, pin third-party actions to the SHA and write the tag in a comment:

```yaml
      - uses: astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951 # v10.4.2
```

Look the SHA up in the action's own repository:

```bash
git ls-remote https://github.com/astral-sh/setup-uv refs/tags/v10.4.2
```

```
36300bab3f61b84e19f32b6bd26b7897f3c7e951	refs/tags/v10.4.2
```

The exercises keep the tags, so that they are easy to read.

## Common mistakes

- A key without `hashFiles`. It never changes, so the cache is never updated.
- Using a cache to pass a result to the next job. A cache can be missing. Use an artifact.
- Forgetting `needs` before a download. The job may start before the upload.
- A secret in `env` at the top of the file.

Press `n` and do the exercise.
