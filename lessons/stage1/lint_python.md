# Ruff: check and format

## Linter and formatter

A **linter** reads your code without running it and reports likely mistakes. A **formatter** rewrites the layout: spaces, line breaks, quotes. It does not change what the code does.

**Ruff** is both. You run it with two commands:

- `ruff check` is the linter.
- `ruff format` is the formatter.

## Set up the example

From the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab ruff_fix
cd playground/ruff_fix
```

- `source .venv/bin/activate` makes `ruff` a command in this terminal.
- `cicd-lab` builds a copy of the practice repo in `playground/ruff_fix/`.

Create the file `stays/extra.py` with these six lines:

```python
import os


def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags
```

## Read one ruff message

```bash
ruff check stays/extra.py
```

Ruff reports two problems. By default each one comes with a picture of the code and a suggested change. This is the first:

```
F401 [*] `os` imported but unused
 --> stays/extra.py:1:8
  |
1 | import os
  |        ^^
help: Remove unused import: `os`
```

The output ends with:

```
Found 2 errors.
[*] 1 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
```

Add `--output-format concise` to get one line per problem:

```bash
ruff check --output-format concise stays/extra.py
```

```
stays/extra.py:1:8: F401 [*] `os` imported but unused
stays/extra.py:4:23: B006 Do not use mutable data structures for parameter defaults
```

![One ruff message, stays/extra.py:1:8: F401 [*] os imported but unused, with a label on each part: file, line, column, rule code, fixable mark and reason.](../../images/stage1/lint_python/ruff_message.png)

The **rule code** names the rule. `ruff rule F401` explains it. The letters name the **rule family**:

| Family | Looks for | Example |
|---|---|---|
| `E` | style errors (pycodestyle) | `E711` comparison to `None` with `==` or `!=` |
| `F` | wrong or unused names (Pyflakes) | `F401` unused import |
| `I` | import order (isort) | `I001` imports not sorted |
| `B` | likely bugs (flake8-bugbear) | `B006` mutable default argument |
| `UP` | old Python syntax (pyupgrade) | `UP006` `List[int]` instead of `list[int]` |

`UP045` is in the same family. It asks for `X | None` instead of `Optional[X]`.

## `ruff check --fix`

```bash
ruff check --fix stays/extra.py
```

The output ends with:

```
Found 2 errors (1 fixed, 1 remaining).
1 unsafe fix available with `--fix --unsafe-fixes`.
```

Ruff removed `import os`. It did not fix `B006`.

- A **safe fix** keeps what the code does. `--fix` applies these.
- An **unsafe fix** may change what the code does. Ruff applies it only with `--unsafe-fixes`. Read it first.

## Why `B006` is a real bug

Python creates a default value once, when it reads the `def` line. Every call shares that one list:

```bash
python -c 'from stays.extra import add_tag; print(add_tag("new")); print(add_tag("sale"))'
```

```
['new']
['new', 'sale']
```

The second call should return `['sale']`. The usual fix is to use `None` as the default and create the list inside the function:

```python
def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags
```

Test for `None` with `is None` or `is not None`, not with `==`.

A related trap is `except:` with no exception name (`E722`). It catches every error, also ones you did not expect. Name the error, or test for the problem with `if`.

## `ruff format`: write or only report

Create `stays/messy.py`:

```python
def total(prices):
    return sum( prices )/len(prices)
```

```bash
ruff format --check stays/messy.py
```

```
unformatted: File would be reformatted
 --> stays/messy.py:2:16
  |
1 | def total(prices):
  -     return sum( prices )/len(prices)
2 +     return sum(prices) / len(prices)
  |

1 file would be reformatted
```

`--check` changes nothing. It ends with exit code 1 when a file needs formatting. Without `--check`, ruff writes the file:

```bash
ruff format stays/messy.py
```

```
1 file reformatted
```

CI uses `--check`. Its job is to answer green or red. A file that CI rewrites on its own machine never reaches your repo.

## The rules live in `pyproject.toml`

A rule file in the repo gives you, your teammates and CI the same result. A setting in one person's editor does not.

Ruff reads the `[tool.ruff]` tables. This example is for another project. The next exercises need other values.

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F"]

[tool.ruff.lint.per-file-ignores]
"scripts/*" = ["E501"]
```

- `line-length` is the longest line allowed. `E501` reports longer ones.
- `target-version` is the oldest Python the code must run on. `UP` uses it to choose what to suggest.
- `select` turns on rule families. Only these run. Without `select`, ruff 0.17.8 uses its own default set, which is much larger.
- `per-file-ignores` turns rules off for files that match a pattern.

## Silence one line, as a last resort

```python
import os  # noqa: F401
```

`# noqa: F401` hides that one rule on that one line. Ruff then reports `All checks passed!`, but the code is the same. Fix the cause first. Use `noqa` only when you know ruff is wrong, and always write the code.

## Common mistakes

- **Editing inside `playground/`.** The next `cicd-lab` run deletes that folder. Put your answers in `exercises/`.
- **Expecting `--fix` to fix everything.** Read what is left and fix it yourself.
- **Running only `ruff check`.** It does not check the layout. Run `ruff format --check` too.
- **Running `cicd-lab` inside `playground/`.** Run it from the course folder: `cd ../..`.

Press `n` and do the exercise.
