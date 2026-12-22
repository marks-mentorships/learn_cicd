# SQLFluff: lint SQL that has Jinja in it

## What a SQL linter sees

**SQLFluff** is a linter and formatter for SQL. It reports problems with:

- **layout**: line breaks, indents, spaces
- **capitals**: `SELECT` or `select`
- **aliases**: missing `as`, or an alias nobody uses
- **references**: a column that does not say which table it comes from

It does not run your query. It cannot tell you that a number is wrong.

## The dialect

SQL differs between databases. A **dialect** is the SQL of one database. SQLFluff needs it to read your file, and stops without one:

```
User Error: No dialect was specified. You must configure a dialect or specify one on the command line using --dialect after the command.
```

DuckDB lets a query start with `from`. Snowflake does not. To see it, start in the course folder:

```bash
source .venv/bin/activate
uv run cicd-lab sqlfluff_fix
cd playground/sqlfluff_fix
echo "from city_revenue select city, revenue" > query.sql
sqlfluff lint --dialect snowflake query.sql
```

```
== [query.sql] FAIL
L:   1 | P:   1 |  PRS | Line 1, Position 1: Found unparsable section: 'from
                       | city_revenue select city, revenue'. Expected: <Sequence:
                       | [<AnyNumberOf: [<Ref: 'DelimiterGrammar'>...,
                       | <Delimited: [<Ref: 'Sta...
WARNING: Parsing errors found and dialect is set to 'snowflake'. Have you configured your dialect correctly?
All Finished!
```

`PRS` means "could not parse". With `--dialect duckdb` there is no `PRS`, only a layout message. The practice repo uses DuckDB.

## dbt models are templates

**dbt** is a tool that builds tables from `select` files called **models**. A model does not name its source table directly. It writes `{{ ref('city_revenue') }}`. The `{{ }}` part is **Jinja**, a template language. dbt replaces it with a real table name before the database sees the SQL.

SQLFluff must do the same first. That step is the **templater**. The `jinja` templater has **dbt builtins**: stand-ins for `ref` and `source`, so it can fill in names without running dbt. Both are on by default in SQLFluff 4.6.1. The team still writes them in the config file, so nobody has to remember the defaults.

`sqlfluff render` shows what the linter reads. Create `warehouse/models/marts/extra.sql` with this one line:

```sql
SELECT city, revenue from {{ ref('city_revenue') }}
```

```bash
sqlfluff render warehouse/models/marts/extra.sql
```

```
SELECT city, revenue from city_revenue
```

![The model with ref('city_revenue') is turned by the templater into SQL with a plain table name, and SQLFluff reports rule messages about that middle text.](../../images/stage1/lint_sql/templating.png)

With the builtins switched off, you get `Undefined jinja template variable: 'ref'`.

## Read one message

```bash
sqlfluff lint warehouse/models/marts/extra.sql
```

```
== [warehouse/models/marts/extra.sql] FAIL
L:   1 | P:   1 | CP01 | Keywords must be lower case. [capitalisation.keywords]
L:   1 | P:   1 | LT09 | Select targets should be on a new line unless there is
                       | only one select target. [layout.select_targets]
All Finished!
```

- `L` is the line and `P` is the position in that line.
- `CP01` is the rule code.
- `[capitalisation.keywords]` is the rule name. It is also how you configure the rule.

## `lint` and `fix`

`sqlfluff lint` only reports. `sqlfluff fix` rewrites the file.

```bash
sqlfluff fix warehouse/models/marts/extra.sql
cat warehouse/models/marts/extra.sql
```

```sql
select
    city,
    revenue
from {{ ref('city_revenue') }}
```

`fix` keeps the Jinja. It does not choose names for you. Put this in the same file:

```sql
select city, sum(revenue)
from {{ ref('city_revenue') }}
group by city
```

Run `sqlfluff fix` on it. It moves the lines, then says:

```
  [1 unfixable linting violations found]
```

Run `sqlfluff lint` to see it: `AL03`, a column expression without an alias. You must pick the name, for example `sum(revenue) as total_revenue`.

`RF02` is another one you fix by hand. In a query with two tables, every column must say which table it comes from, as in `bookings.city`. SQLFluff cannot know which table you mean.

## The `.sqlfluff` file

SQLFluff reads `.sqlfluff` in your project. The file is in the repo, so you, your teammates and CI get the same result. This example is for another project. Your exercise needs other values.

```ini
[sqlfluff]
dialect = snowflake
templater = jinja
max_line_length = 120

[sqlfluff:templater:jinja]
apply_dbt_builtins = True

[sqlfluff:rules:capitalisation.keywords]
capitalisation_policy = upper
```

- `[sqlfluff]` holds the main settings: dialect, templater, longest line.
- `[sqlfluff:templater:jinja]` holds the settings of the jinja templater.
- `[sqlfluff:rules:capitalisation.keywords]` configures one rule by its name.

The default `capitalisation_policy` is `consistent`: SQLFluff picks the style it sees first. Set `lower` or `upper` to decide it yourself.

## Common mistakes

- **Running `fix` without reading the diff.** Look at what changed with `git diff` before you commit.
- **Thinking a green lint means correct numbers.** Linting does not run the query. `dbt build` and tests do that.
- **Editing inside `playground/`.** The next `cicd-lab` run deletes that folder. Put your answers in `exercises/`.

Press `n` and do the exercise.
