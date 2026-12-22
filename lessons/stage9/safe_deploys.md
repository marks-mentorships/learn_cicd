# Deploy without breaking what works

The checks passed and the change is merged. Nobody sees it yet. To **deploy** is to put the new version where people use it.

## What production is here

**Production** is the version that people read. In this course it is a folder:

- `site/releases/` holds one folder per version, each with its own `stays.duckdb`.
- `site/current` is a **link** that points at one of those folders. Readers always open `site/current/stays.duckdb`.

A link (a symbolic link) is a small file that says "look over there". In your job, production may be a warehouse schema, a bucket or a server. The idea is the same.

![Readers open site/current. The link current moves from release 1.3.0 to 1.4.0 after the smoke test passes, and a dashed arrow shows the way back to 1.3.0.](../../images/stage9/safe_deploys/releases.png)

## The five moves

1. **Build aside.** Build the new version away from the file that readers use.
2. **Smoke test.** Ask the finished result a few quick questions.
3. **Switch.** Point `current` at the new folder.
4. **Stop on failure.** If the build or the test fails, do not switch. Readers notice nothing.
5. **Go back.** If something is wrong later, point `current` at the release before.

A **smoke test** is short and blunt: is there anything here at all? Ours is `scripts/smoke_test.py`. It counts the rows of `prod.city_revenue` and adds up the revenue. It fails when either is zero.

The tests before the merge check the code. The smoke test checks the thing you are about to publish, built from the data of today.

## Worked example: all tests green, nothing to show

Start a lab, from the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab deploy_script
cd playground/deploy_script
export DEPLOY_DIR="$PWD/site"
```

Build release 1.3.0 in its own folder:

```bash
mkdir -p site/releases/1.3.0
(cd warehouse && STAYS_DB="$DEPLOY_DIR/releases/1.3.0/stays.duckdb" dbt build --target prod --quiet)
python scripts/smoke_test.py site/releases/1.3.0/stays.duckdb
```

```
4 cities, revenue 26428.00
```

- `STAYS_DB` tells the dbt project which database file to write.
- `--target prod` writes to the schema `prod`.
- `--quiet` hides the progress lines.

The test passed, so switch. Then ask where the link points:

```bash
ln -sfn "$DEPLOY_DIR/releases/1.3.0" site/current
basename "$(readlink site/current)"
```

```
1.3.0
```

- `ln -s` makes a symbolic link. `-f` replaces one that is already there.
- `-n` treats `current` as the link itself, not as the folder behind it. Without `-n`, the second deploy puts a new link inside the old release, and `current` does not move.
- `readlink` prints where a link points. `basename` keeps the last part of that path.

Now the app has a bug: it exports every paid booking as pending. Change the data the same way, and build 1.4.0:

```bash
sed "s/,paid,/,pending,/" warehouse/seeds/raw_bookings.csv > b.csv && mv b.csv warehouse/seeds/raw_bookings.csv
mkdir -p site/releases/1.4.0
(cd warehouse && STAYS_DB="$DEPLOY_DIR/releases/1.4.0/stays.duckdb" dbt build --target prod)
```

The last line of the output, without the time:

```
Done. PASS=21 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=21
```

Everything is green. `pending` is an allowed status, so no data test complains. Now the smoke test:

```bash
python scripts/smoke_test.py site/releases/1.4.0/stays.duckdb
```

```
0 cities, revenue 0.00
smoke test failed: city_revenue is empty
```

It exits with code 1, so you do not switch. Readers still have the good file:

```bash
basename "$(readlink site/current)"
python scripts/smoke_test.py site/current/stays.duckdb
```

```
1.3.0
4 cities, revenue 26428.00
```

## Switch and go back

Put the data back, build 1.4.0 again, test it, switch:

```bash
git restore warehouse/seeds
(cd warehouse && STAYS_DB="$DEPLOY_DIR/releases/1.4.0/stays.duckdb" dbt build --target prod --quiet)
python scripts/smoke_test.py site/releases/1.4.0/stays.duckdb
ln -sfn "$DEPLOY_DIR/releases/1.4.0" site/current
basename "$(readlink site/current)"
```

```
4 cities, revenue 26428.00
1.4.0
```

Going back is the same command with the old version. Nothing is built:

```bash
ln -sfn "$DEPLOY_DIR/releases/1.3.0" site/current
basename "$(readlink site/current)"
```

```
1.3.0
```

The switch takes a very short moment, but it may not be one single step. On a Mac, `ln -f` removes the old link and then makes the new one. A reader who opens the file exactly in between gets an error.

## Run it twice

A deploy gets repeated: the network drops, or someone presses **Re-run**. A second run of the same version must work and give the same result. It must also be safe when that version is the live one.

So the script never builds in the folder that readers use. It builds in a side folder, and moves only the tested file into the release folder:

```bash
new="$DEPLOY_DIR/releases/.new"
release="$DEPLOY_DIR/releases/$VERSION"
rm -rf "$new"
mkdir -p "$new"
# build into "$new/stays.duckdb" and smoke test it here
mkdir -p "$release"
mv "$new/stays.duckdb" "$release/stays.duckdb"
```

- `rm -rf "$new"` clears what a dead run left behind.
- `mv` inside one disk replaces the old file in one step. A reader gets the old file or the new one.
- If the build or the smoke test fails, `mv` never runs. The live file stays as it was.

Give every change a new version number anyway. A rebuilt release replaces its old file, so you cannot go back to it.

## A script must stop at the first failure

A shell script runs the next line even when the line before failed. So a script can fail its smoke test and still switch. This line changes that:

```bash
set -euo pipefail
```

- `-e` stops the script at the first command that fails.
- `-u` stops it when a variable is not set, such as a missing `VERSION`.
- `-o pipefail` makes a pipe fail when any command in it fails.

Write one command per line. `-e` does not stop at a command that fails before `&&`. Here `false` stands for a smoke test that fails:

```bash
bash -c 'set -e
false && echo "switch"
echo "deployed"'
echo $?
```

```
deployed
0
```

The switch did not happen, but the script says `deployed` and ends with 0, so CI turns green.

## For the exercise

The script calls `dbt` and `python` from the course's environment. Run `source .venv/bin/activate` in the course folder before you try it.

## Common mistakes

- Moving the link first and building after. Readers see a half built file.
- Forgetting `set -euo pipefail`, so a failed test does not stop the switch.
- Thinking that green data tests are enough. They did not see the empty revenue.
- `ln -sf` without `-n`.

Press `n` and do the exercise.
