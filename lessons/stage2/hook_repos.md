# Hooks from other repos, and their limits

## repo, rev, hooks

Many projects publish ready-made hooks. You point at their repo instead of writing `entry` yourself.

```yaml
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
```

- `repo`: where the hook comes from.
- `rev`: which version of that repo.
- `hooks`: which hooks you want from it, by `id`. The project decides the ids.
- `args`: extra options that pre-commit adds to the hook's command.
- `files`: the same path filter as in a local hook. The `sqlfluff-lint` hook already asks for SQL files only, so the folder is enough here.

`repo: local` uses the tools installed on your computer. A published repo brings its own copy of the tool, at the version in `rev`.

The published `ruff-format` hook runs without `--check`. It rewrites the file and fails the commit, unlike the local hook that only reports. Look at the change, `git add` the file and commit again.

## Pin rev to a tag

A **tag** is a fixed name for one version. A branch such as `main` moves whenever somebody pushes to it, so two people with the same config could run different checks. To **pin** is to write the exact version.

Each project names its tags its own way. ruff-pre-commit writes `v0.17.8`. sqlfluff writes `4.6.1`, with no `v`. Check the project's tag list.

![A pre-commit config with three repo blocks, each rev pointing to a tag in that project's tag list: v6.0.0, v0.17.8 and 4.6.1.](../../images/stage2/hook_repos/rev_to_tag.png)

With `rev: v4.6.1` for sqlfluff, the run stops with an error. It contains this line:

```
error: pathspec 'v4.6.1' did not match any file(s) known to git
```

## The first run downloads

pre-commit downloads each hook repo and builds a separate environment for it. This needs the internet and takes longer than later runs:

```
[INFO] Initializing environment for https://github.com/pre-commit/pre-commit-hooks.
[INFO] Initializing environment for https://github.com/astral-sh/ruff-pre-commit.
[INFO] Initializing environment for https://github.com/sqlfluff/sqlfluff.
[INFO] Installing environment for https://github.com/pre-commit/pre-commit-hooks.
[INFO] Once installed this environment will be reused.
[INFO] This may take a few minutes...
```

The same three `Installing` lines follow for each of the other two repos. With the config above installed, the commit that adds it then shows:

```
check yaml...............................................................Passed
detect private key.......................................................Passed
check for added large files..............................................Passed
ruff check...........................................(no files to check)Skipped
ruff format..........................................(no files to check)Skipped
sqlfluff-lint........................................(no files to check)Skipped
[main f318ba0] Use published hooks
```

## Useful small hooks

- `check-yaml`: the YAML files can be read.
- `detect-private-key`: no private key gets committed.
- `check-added-large-files`: no large file gets committed. Its limit is 500 KB unless you set `--maxkb`.

Git keeps every committed file in its history, so a big CSV is much easier to stop than to remove. Here is an example from An's repo, with the config above installed. She stages a 700 KB CSV and commits:

```bash
git add seeds_big.csv
git commit -m "Add export"
```

```
check yaml...........................................(no files to check)Skipped
detect private key.......................................................Passed
check for added large files..............................................Failed
- hook id: check-added-large-files
- exit code: 1

seeds_big.csv (701 KB) exceeds 500 KB.
```

The `ruff` and `sqlfluff` lines follow, all skipped. There is no commit.

This hook looks only at files that are being **added**. A large file that is already committed passes, even with `pre-commit run --all-files`. To check those too, add `--enforce-all` to its `args`.

## Update the versions

```bash
pre-commit autoupdate
```

It moves every `rev` to the latest tag and rewrites your config:

```
[https://github.com/pre-commit/pre-commit-hooks] updating v5.0.0 -> v6.0.0
[https://github.com/astral-sh/ruff-pre-commit] updating v0.14.0 -> v0.17.8
[https://github.com/sqlfluff/sqlfluff] updating 4.0.0 -> 4.6.1
```

This output is from a config with older versions. Run it on a day you have time to read the new messages, then commit the change. Do not run it on your exercise: the check expects the versions in the task.

## Hooks do not replace CI

Anybody can skip the hooks:

```bash
git commit --no-verify -m "Add export"
```

The 700 KB file goes straight in. A clone where nobody ran `pre-commit install` runs no hooks at all. Hooks are fast help for the person who writes the code. The same checks must also run in **CI**, on the shared server, where nobody can skip them from their laptop. You build that from Stage 4 on.

## Common mistakes

- **`rev: main`.** A branch moves. Use a tag.
- **Adding or dropping the `v`.** Copy the tag as the project writes it.
- **The old id `ruff`.** ruff-pre-commit lists it as a legacy alias. Write `ruff-check`.
- **No internet on the first run.** pre-commit cannot download the hook repos.

Press `n` and do the exercise.
