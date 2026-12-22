# dbt build as a check

An changes a model on Monday. On Tuesday Hoa's dashboard shows a wrong number. CI should have built the warehouse before the merge. The tool for that is dbt.

## dbt in five minutes

**dbt** turns SQL files into tables and views in a database.

- A **model** is one `select` statement in one `.sql` file. dbt creates a view or a table from it.
- A **seed** is a CSV file that dbt loads as a table.
- `{{ ref('stg_listings') }}` means "the model or seed named `stg_listings`". dbt uses these links to know what to build first.
- A **data test** is a query that looks for bad rows. No rows: the test passes. Any row: it fails.

The practice repo keeps its dbt project in `warehouse/`. Tests are written in a `.yml` file next to the models, under the column they check:

```yaml
models:
  - name: stg_listings
    columns:
      - name: listing_id
        data_tests: [unique, not_null]
      - name: city
        data_tests:
          - accepted_values:
              arguments:
                values: [Hanoi, Hoi An, Da Nang, Sa Pa]
```

dbt has four built-in tests:

| Test | It fails when |
|---|---|
| `unique` | a value appears twice |
| `not_null` | a value is empty |
| `accepted_values` | a value is not in your list `values` |
| `relationships` | a value has no match in another model (`to` and `field`) |

A test that needs settings takes them under `arguments:`. A test without settings is just its name.

## Test where the problem is still visible

`fct_bookings` uses an `inner join` to add the listing to each booking. A booking whose listing does not exist drops out of that join. A test on `fct_bookings` never sees it.

In this lab booking 44 points to listing 99, which does not exist. No test looks for it yet:

```bash
cd ~/learn_cicd
uv run cicd-lab data_tests --variant orphan_booking
cd playground/data_tests/warehouse
dbt build
```

```
Done. PASS=13 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=13
```

Green, but the data is broken. Ask both tables for booking 44:

```bash
python -c "import duckdb; db = duckdb.connect('stays.duckdb'); db.sql('select booking_id, listing_id from dev.stg_bookings where booking_id = 44').show(); db.sql('select booking_id, listing_id from dev.fct_bookings where booking_id = 44').show()"
```

```
┌────────────┬────────────┐
│ booking_id │ listing_id │
│   int32    │   int32    │
├────────────┼────────────┤
│         44 │         99 │
└────────────┴────────────┘

┌────────────┬────────────┐
│ booking_id │ listing_id │
│   int32    │   int32    │
└────────────┴────────────┘
          0 rows         
```

The first result is the staging model. The second is the final table. If `dbt: command not found` appears, run `source ~/learn_cicd/.venv/bin/activate`.

So check links before the join. A `relationships` test looks like this. It says that each `user_id` in `stg_bookings` must exist in `stg_users`:

```yaml
  - name: stg_bookings
    columns:
      - name: user_id
        data_tests:
          - relationships:
              arguments:
                to: ref('stg_users')
                field: user_id
```

A data test is about rows. A **unit test** is about code: it gives the code a made-up input and compares the output. You wrote unit tests with pytest earlier. dbt has unit tests too, but this course does not use them.

## dbt build

Run it in the folder that holds `dbt_project.yml`, here `warehouse/`:

```bash
dbt build
```

`dbt build` loads seeds, builds models and runs tests, in the order set by `ref`. When a test fails, dbt skips everything that depends on the tested model.

![dbt build goes from left to right: the test on stg_listings fails on Sapa Town, so fct_bookings and city_revenue are skipped.](../../images/stage7/dbt_build_in_ci/skip_after_fail.png)

So a green `dbt build` proves three things for this data: the SQL runs, the models fit together and every test passes. It does not prove that the numbers are right where no test looks.

## Exit codes

CI reads only the exit code.

| Code | Meaning |
|---|---|
| 0 | all good |
| 1 | a model or a test failed |
| 2 | dbt could not run: a wrong option, an unknown target, a `ref` to a model that does not exist |

## DuckDB as a CI warehouse

**DuckDB** is a database in one file. It needs no server and no account. Every job on a GitHub-hosted runner starts on a fresh machine, so the file is gone after the job. (Checked in GitHub's documentation on 2026-12-22.)

## Targets

A **target** is a named place to build in. It is set in `profiles.yml`. You choose one with `--target`.

| Target | Who uses it |
|---|---|
| `dev` | you, on your laptop |
| `ci` | the check on a pull request |
| `prod` | the deploy |

CI has its own target and schema, so a pull request never writes over your work or over production tables.

Two pull requests can each get a schema of their own. dbt reads an environment variable with `env_var`, and the second argument is the value to use when the variable is not set:

```yaml
schema: "{{ env_var('DBT_SCHEMA', 'ci') }}"
```

The double quotes are needed, because YAML gives `{` its own meaning. In a workflow, the number of the pull request is `${{ github.event.number }}`, so `pr_${{ github.event.number }}` gives `pr_12` for pull request 12.

## Keep the results

dbt writes `target/run_results.json` with the status of each node (seed, model or test). Upload it as an artifact to read it after the run.

Two details of the workflow:

- `working-directory:` changes the folder of a `run` step only. The `path:` of `actions/upload-artifact` still starts at the top of the repo.
- A step after a failed step is skipped. `if: always()` runs it anyway.

## Worked example

Listing 7 gets the city `Sapa Town`, which is not in the accepted list. Build the lab with that mistake:

```bash
cd ~/learn_cicd
uv run cicd-lab dbt_job --variant bad_city
cd playground/dbt_job/warehouse
dbt build --target ci
echo $?
```

`echo $?` prints the exit code of the last command.

The end of the output:

```
11 of 21 FAIL 1 accepted_values_stg_listings_city__Hanoi__Hoi_An__Da_Nang__Sa_Pa  [FAIL 1 in 0.11s]
...
14 of 21 SKIP relation ci.fct_bookings ......................................... [SKIP]
...
19 of 21 SKIP relation ci.city_revenue ......................................... [SKIP]
...
[ERROR]: in test accepted_values_stg_listings_city__Hanoi__Hoi_An__Da_Nang__Sa_Pa (models/staging/staging.yml)
  Got 1 result, configured to fail if != 0

Done. PASS=12 WARN=0 ERROR=1 SKIP=8 NO-OP=0 REUSED=0 TOTAL=21
1
```

With good data, and a schema for pull request 12:

```bash
cd ~/learn_cicd
uv run cicd-lab dbt_job
cd playground/dbt_job/warehouse
DBT_SCHEMA=pr_12 dbt build --target ci
```

```
19 of 21 START sql table model pr_12.city_revenue .............................. [RUN]
19 of 21 OK created sql table model pr_12.city_revenue ......................... [OK 4 in 0.03s]
...
Done. PASS=21 WARN=0 ERROR=0 SKIP=0 NO-OP=0 REUSED=0 TOTAL=21
```

## Common mistakes

- **Testing only the final table.** A join can drop the bad row before the test sees it.
- **Writing test settings without `arguments:`.** Put `to`, `field` and `values` under it.
- **No quotes around `{{ ... }}` in a `.yml` file.** YAML cannot read the line.
- **Uploading `target/run_results.json`.** From the top of the repo the path starts with `warehouse/`.
- **No `if: always()`.** The results are lost exactly when you need them.

Press `n` and do the exercise.
