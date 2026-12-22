## Hint 1

One command installs the hook. It writes `.git/hooks/pre-commit`. You need it once per clone.

## Hint 2

After the hook stops the commit, the file is still staged with the mistake in it. Fix the file, stage the new version, then commit again.

## Hint 3

TODO 1: `pre-commit install`

TODO 2:

```bash
ruff check --fix stays/greet.py
git add stays/greet.py
git commit -m "Add greeting"
```
