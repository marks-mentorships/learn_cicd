# What a pre-commit hook does

## A script that git runs

A **git hook** is a script that git runs at a certain moment. The **pre-commit hook** runs after you type `git commit` and before the commit is made. If the script ends with an exit code that is not 0, git stops and there is no commit.

That makes it a good place for fast checks. An, the analyst, fixes a mistake while the code is still in front of her, before anyone else sees it.

![git commit on the left, a gate with ruff and sqlfluff in the middle, a new commit on the right, and an arrow from the gate back to the staging area.](../../images/stage2/hook_basics/hook_gate.png)

## pre-commit: one YAML file, many hooks

Writing hook scripts by hand is tedious. The **pre-commit** tool writes the script for you. You list your checks in one file, `.pre-commit-config.yaml`, at the top of the repo, and commit that file so the whole team shares it.

```yaml
repos:
  - repo: local
    hooks:
      - id: ruff-check
        name: ruff check
        entry: ruff check --force-exclude
        language: unsupported
        types: [python]
```

- `repo: local`: the hook is defined here, not downloaded from another project.
- `id`: the short name of the hook. You use it in `pre-commit run ruff-check`.
- `name`: the text printed while it runs.
- `entry`: the command to run. pre-commit adds the matching file names to the end of it.
- `language: unsupported`: run the command as it is, with the tools you already have. Older configs write `system`, the old name for the same thing.
- `types: [python]`: give the hook only Python files.

`--force-exclude` tells ruff to respect your exclude list even when it is given file names.

## Install it, once per clone

The config file alone does nothing. In every new clone, run this once. Activate the course environment first, so that `pre-commit` and `ruff` are found.

Try the examples in a practice copy. Build it from the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab hook_blocks_commit
cd playground/hook_blocks_commit
pre-commit install
```

```
pre-commit installed at .git/hooks/pre-commit
```

That file is a short script which calls pre-commit. Git does not copy `.git/hooks` when somebody clones a repo, so each person installs it.

## What happens on git commit

Make a file with an import that nothing uses, stage it and commit:

```bash
printf 'import sys\n\n\ndef wave(name):\n    return f"tam biet {name}"\n' > stays/wave.py
git add stays/wave.py
git commit -m "Add wave"
```

```
ruff check...............................................................Failed
- hook id: ruff-check
- exit code: 1

F401 [*] `sys` imported but unused
 --> stays/wave.py:1:8
  |
1 | import sys
  |        ^^^
help: Remove unused import: `sys`
  |
  - import sys
1 |
  |

Found 1 error.
[*] 1 fixable with `--fix`.
```

Read it from the top:

- `ruff check ... Failed`: the hook's name and result.
- `hook id` and `exit code`: which hook failed, and how the command ended.
- The rest is ruff's own message: the rule, the file, the line.

`git log --oneline` shows that nothing was committed. Fix the file, **stage the new version**, and commit again:

```bash
ruff check --fix stays/wave.py
git add stays/wave.py
git commit -m "Add wave"
```

```
Found 1 error (1 fixed, 0 remaining).
ruff check...............................................................Passed
[main 0700251] Add wave
 1 file changed, 4 insertions(+)
 create mode 100644 stays/wave.py
```

Your commit hash will differ.

## A hook that changes a file also fails

Ruff has two ways to treat formatting:

- `ruff format --check` only reports files that are not formatted.
- `ruff format` rewrites them.

Say a hook uses `entry: ruff format --force-exclude`, without `--check`, and you commit a messy file:

```
ruff format..............................................................Failed
- hook id: ruff-format
- files were modified by this hook

1 file reformatted
```

The commit stops, even though the file is now fine. The fixed version is in your folder, not yet staged. Look at it with `git diff`, then `git add` it and commit again.

## Which files a hook gets

On `git commit`, a hook gets only the **staged** files, the ones in this commit. To check every file git tracks, run:

```bash
pre-commit run --all-files
```

Two keys narrow the list further. A file must match both.

| Key | Matches by | Example |
|---|---|---|
| `types` | the kind of file | `types: [python]` |
| `files` | a regular expression on the path from the top of the repo | `files: ^stays/.*\.py$` |

In `^stays/.*\.py$`, `^` means "the path starts here", `.*` means "anything", `\.` is a real dot, and `$` means "the path ends here". So `stays/clean.py` matches and `tests/test_nights.py` does not.

When no staged file matches, the hook does not run. It prints `(no files to check)Skipped`, and that counts as success.

## Test your exercise file

`cicd-lab <id>` copies your exercise file into the practice repo and commits it. After you edit the file, go back to the course folder and run `cicd-lab` again. It rebuilds `playground/<id>/` from scratch.

## Common mistakes

- **Forgetting `pre-commit install`.** Commits go through and no hook runs.
- **The environment is not active.** The hook fails with ``Executable `ruff` not found``. Run `source .venv/bin/activate` in the course folder.
- **Editing the config and not staging it.** The commit stops with `Your pre-commit configuration is unstaged.` Run `git add .pre-commit-config.yaml`.
- **Fixing a file and not staging it again.** The commit still holds the old version, so the hook fails again.
- **A new file that you never added.** `--all-files` means all files that git knows. Run `git add` first.

Press `n` and do the exercise.
