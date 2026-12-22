## Hint 1

Look at three things: when the link moves, how the new file gets from `$new` to `$release`, and what the script does after a command fails.

## Hint 2

`set -euo pipefail` at the top stops the script at the first failure. Smoke test the file in `$new`, then use `mkdir -p`, `mv` and `ln`, in that order. Move the `ln` line below the smoke test.

## Hint 3

Start with `set -euo pipefail`. End with:

```bash
python scripts/smoke_test.py "$new/stays.duckdb"
mkdir -p "$release"
mv "$new/stays.duckdb" "$release/stays.duckdb"
ln -sfn "$release" "$DEPLOY_DIR/current"

echo "deployed $VERSION"
```

and delete the `ln` line at the top.
