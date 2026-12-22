# Build only what changed

## The problem

Imagine 300 models. An changes one line in one of them. CI builds all 300, and the pull request waits 40 minutes. **Slim CI** builds only what changed, and reads the rest from production.

## The manifest

Each time dbt reads your project, it writes `target/manifest.json`. The **manifest** describes every model: its SQL (as a checksum), its links, and the table it becomes. After a production build, save a copy. This saved copy is the **state** of production.

```bash
dbt build --target prod
mkdir -p ../prod-state
cp target/manifest.json ../prod-state/
```

Copy it right away. The next dbt command writes `target/manifest.json` again.

The state must come from production, not from the pull request. A manifest of the changed code compared with the changed code shows no difference.

## Select what changed

- `--state ../prod-state` names the folder with the old manifest.
- `--select state:modified` takes the models, seeds and tests that differ from it.
- The `+` in `state:modified+` also takes everything **after** them.

A comment added to a model file counts as a change.

## Defer to production

CI's schema starts empty. `city_revenue` needs `fct_bookings`, but you did not build it there. `--defer` tells dbt: when a `ref` points to a model that is not selected, and it is not in the target schema, use the table named in the state manifest.

![Production holds the whole chain. The pull request builds only city_revenue in ci, and its ref reads fct_bookings from prod.](../../images/stage7/slim_ci/defer_to_prod.png)

If the target schema already holds an old `fct_bookings`, dbt reads that one. A fresh CI machine has no such leftover. (`--favor-state` makes dbt use the production table anyway.)

In this course `ci` and `prod` are two schemas in one DuckDB file, because the CI connection must be able to read the deferred tables. In a cloud warehouse they are two schemas or databases in one account.

## Worked example

Build a lab. It has a changed `city_revenue` model in `change/`, with one new column, `paid_nights`.

```bash
cd ~/learn_cicd
uv run cicd-lab slim_commands
cd playground/slim_commands/warehouse
```

If your shell says `dbt: command not found`, run `source ~/learn_cicd/.venv/bin/activate`. Build production, save the state, then make the change:

```bash
dbt build --target prod --quiet
mkdir -p ../prod-state
cp target/manifest.json ../prod-state/
cp ../change/city_revenue.sql models/marts/city_revenue.sql
```

`dbt ls` lists nodes without building them. It takes the same options as `dbt build`:

```bash
dbt ls --quiet --select state:modified+ --state ../prod-state
```

```
stays.marts.city_revenue
stays.marts.not_null_city_revenue_city
stays.marts.unique_city_revenue_city
```

One model and its two tests. The whole project has 21 nodes. Now build that list in `ci`, by giving `dbt build` the target, the selection, the state and `--defer`. The result:

```
1 of 3 START sql table model ci.city_revenue ................................... [RUN]
1 of 3 OK created sql table model ci.city_revenue .............................. [OK 4 in 0.08s]
2 of 3 START test not_null_city_revenue_city ................................... [RUN]
3 of 3 START test unique_city_revenue_city ..................................... [RUN]
3 of 3 PASS unique_city_revenue_city ........................................... [PASS in 0.02s]
2 of 3 PASS not_null_city_revenue_city ......................................... [PASS in 0.03s]

Done. PASS=3 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=3
```

The compiled SQL of `ci.city_revenue` reads `from "stays"."prod"."fct_bookings"`. Here `stays` is the name of the database file, `stays.duckdb`.

## In a workflow

A pull request job starts on a fresh machine. It has no production state. The deploy workflow (Stage 9) saves it as an **artifact** named `prod-state`, with `manifest.json` and `stays.duckdb`. The job downloads it with the GitHub CLI:

```bash
run_id=$(gh run list --workflow deploy.yml --branch main --status success --limit 1 --json databaseId --jq '.[0].databaseId')
gh run download "$run_id" --name prod-state --dir prod-state
```

- `gh run list` finds the id of the last successful deploy on `main`.
- `gh run download` fetches the artifact of that run into `prod-state/`.
- `gh` needs the token in `GH_TOKEN`.

The token may only do what `permissions:` allows. `gh` reads runs and artifacts, which needs `actions: read`. Checkout needs `contents: read`. Once you name one permission, every other one is `none`. (Checked in GitHub's documentation on 2026-12-22.)

The manifest says where the production tables are. The tables themselves are in `stays.duckdb`, so the job also copies that file into `warehouse/`, under the same name.

## What slim CI misses

It compares your **project files**. It does not look at data that arrives in the warehouse. New bad rows from the app change no file, so nothing is selected. (An edit to a small seed CSV is a file change, and dbt does see it.) Run the full `dbt build` on a schedule too.

## Common mistakes

- **Copying the manifest too late.** The next dbt command overwrites it.
- **Wrong state folder.** dbt runs in `warehouse/`, so the folder is `../prod-state`. A folder without a manifest gives `Got a state selector method, but no comparison manifest`.
- **Forgetting `--defer`.** The `ref` points into the empty `ci` schema, and dbt says `Table with name fct_bookings does not exist!`.
- **Running the script twice in one lab.** The second production build already has the change, so dbt prints `Nothing to do`. Run `uv run cicd-lab slim_commands` again first.
- **No first deploy yet.** Without a successful deploy there is no production state to download.

Press `n` and do the exercise.
