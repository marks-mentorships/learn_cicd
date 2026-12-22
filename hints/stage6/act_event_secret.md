## Hint 1

The first word after `act` is the event. The three options are `-W`, `-j` and `-s`.

## Hint 2

`-W` takes the path of a workflow file. `-j` takes a job id. `-s NAME` reads the value from the environment variable with that name.

## Hint 3

`act push --trust-project-actrc -W .github/workflows/api.yml -j api -s BOOKING_API_TOKEN`
