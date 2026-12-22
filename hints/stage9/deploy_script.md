## Hint 1

Two things are in the wrong place or missing: when the link moves, and what the script does after a command fails.

## Hint 2

`set -euo pipefail` at the top stops the script at the first failure. Move the `ln` line below the smoke test.

## Hint 3

Start with `set -euo pipefail`. End with:

```bash
python scripts/smoke_test.py "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
```

and delete the `ln` line at the top.
