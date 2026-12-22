## Hint 1

Run one job at a time with `-j test` and `-j warehouse`. What files does the first job have when `uv sync` starts?

## Hint 2

The job `test` never copies the repo onto the runner. The job `warehouse` runs dbt at the top of the repo, but `dbt_project.yml` and `profiles.yml` are in a folder, so dbt cannot find them.

## Hint 3

Add `- uses: actions/checkout@v7` as the first step of `test`, and `working-directory: warehouse` under the dbt step.
