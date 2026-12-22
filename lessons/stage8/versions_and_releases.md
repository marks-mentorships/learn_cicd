# Versions, tags and releases

A **release** is a named point in your repo: "this is what runs, and this is what changed". The people who read your tables can then say which version they see.

## Major, minor, patch

A **semantic version** has three numbers: `MAJOR.MINOR.PATCH`. Ask one question: what must a reader of the tables do?

| Raise | When | Example in a data repo | From 1.3.0 |
|---|---|---|---|
| major | Readers must change something | A column is renamed or removed | 2.0.0 |
| minor | Something new, old things still work | A new model | the middle number goes up |
| patch | A fix, nothing new | A typo in a city name | 1.3.1 |

When a number goes up, the numbers to its right go back to 0.

## The version is in one place

In `stays`, the version is in `pyproject.toml`. Build a lab copy of the repo from the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab release_workflow
cd playground/release_workflow
uv version
uv version --short
```

```
stays 1.3.0
1.3.0
```

`uv version <number>` sets a new one. Try a major release:

```bash
uv version 2.0.0
git status --short
```

The first time in a lab, `uv` also creates `.venv` there and lists the packages it installs. It warns that `VIRTUAL_ENV` does not match: you activated the course's `.venv`, and `uv` uses the lab's own. The output ends with:

```
stays 1.3.0 => 2.0.0
 M pyproject.toml
 M uv.lock
```

Two files changed, because `uv.lock` records the project's version too. Commit both, or `uv sync --locked` fails in CI. Put them back before you go on:

```bash
git restore pyproject.toml uv.lock
```

## The changelog is for people

`CHANGELOG.md` says what changed **for the readers of the tables**. It is not the list of commits. This is the top of the 1.3.0 changelog of `stays`:

```markdown
## 1.3.0

- Add the `city_revenue` model.

## 1.2.1

- Fix the `Hanio` typo in listing cities.
```

`city_revenue` was new and broke nothing, so 1.2.1 became 1.3.0.

News that is not released yet goes under a heading `## Unreleased`. At release time you replace that heading with the new number.

## A tag marks one commit

A **branch** moves: each new commit moves it forward. A **tag** stays on its commit.

An **annotated tag** also stores who made it, when, and a message. Make it with `-a`, after the release commit:

```bash
git tag -a v1.3.0 -m "Release 1.3.0"
git log --oneline --decorate
git show v1.3.0 --no-patch
```

```
74fc874 (HEAD -> main, tag: v1.3.0) Start the stays repo
tag v1.3.0
Tagger: An <an@example.com>
Date:   Tue Dec 22 20:31:28 2026 +0700

Release 1.3.0

commit 74fc874da81c8a7aa857b7604cbb033a95019ea2
Author: An <an@example.com>
Date:   Mon Jan 5 10:00:00 2026 +0000

    Start the stays repo
```

Your hashes, name and dates differ. `git cat-file -t v1.3.0` prints `tag` for an annotated tag. For a tag made without `-a` it prints `commit`.

**Pushing a branch does not push the tag.** Push it by name:

```bash
git push origin main      # the commits, not the tag
git push origin v1.3.0    # the tag
```

(The lab copy has no `origin`, so these two lines are for your own repo.)

Do not move a tag that you pushed. Other people and tools already have it. If the release is wrong, fix it and release the next patch number.

## A workflow that starts on a tag

```yaml
on:
  push:
    tags: ["v*"]
```

`v*` matches tags that begin with `v`. With only `tags` under `push`, a push to a branch does not start the workflow.

![A line of commits on main with flags v1.2.1 and v1.3.0, and an arrow from the second flag to release.yml and on to the release notes.](../../images/stage8/versions_and_releases/two_flags.png)

## Check the tag before you publish

The tag is text that somebody typed. The version is in `pyproject.toml`. If they disagree, the release has the wrong name. In the lab:

```bash
GITHUB_REF_NAME=v1.3.0
test "$GITHUB_REF_NAME" = "v$(uv version --short)"; echo $?
GITHUB_REF_NAME=v2.0.0
test "$GITHUB_REF_NAME" = "v$(uv version --short)"; echo $?
```

```
0
1
```

- On GitHub, `GITHUB_REF_NAME` holds the tag name. You do not set it.
- `$(...)` is replaced by the output of the command inside.
- Exit code 1 fails the step, and the steps after it do not run.

## Create the release

`gh release create` makes a release page on GitHub for a tag.

```yaml
- name: Create the release
  env:
    GH_TOKEN: ${{ github.token }}
  run: gh release create "$GITHUB_REF_NAME" --verify-tag --generate-notes
```

- `GH_TOKEN` gives `gh` the token of this run.
- `--verify-tag` stops if the tag does not exist in the repository on GitHub.
- `--generate-notes` asks GitHub to write the title and notes itself. It does **not** read your `CHANGELOG.md`.

Creating a release writes to the repository, so the workflow needs this permission:

```yaml
permissions:
  contents: write
```

When you list permissions, every one you do not list is off.

## Common mistakes

- **Tagging before the commit.** The tag points at the old version.
- **Forgetting `uv.lock`.** `uv version` changes it, so commit it with `pyproject.toml`.
- **Expecting `git push` to send tags.** Push the tag by name.
- **Forgetting `-a`.** You get a plain tag with no author or message.

Press `n` and do the exercise.
