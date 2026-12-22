# A real run on your own computer

To try a workflow on GitHub you commit, push and wait. When it fails, you do it again, and the history fills with `fix ci` commits.

**act** is a tool that runs your workflow on your own computer. Each job runs in a Docker **container**. There is no push and no waiting for GitHub.

![act on your laptop reads demo.yml and starts one container for each job, lint and test, while the cable to GitHub is unplugged.](../../images/stage6/run_with_act/laptop_run.png)

You need Docker and act for this lesson and the next 3 exercises. No Docker? Press `s` on each exercise to skip it.

## Install act

The course is tested with act **0.2.99**.

**Mac:**

```bash
brew install act
```

Homebrew installs its newest version, which may be later than 0.2.99.

**WSL:** turn on WSL integration in Docker Desktop. Then download the release file and put `act` in `/usr/local/bin`. On an ARM PC, use the file that ends in `arm64`.

```bash
mkdir -p /tmp/act && cd /tmp/act
curl -LO https://github.com/nektos/act/releases/download/v0.2.99/act_Linux_x86_64.tar.gz
tar xzf act_Linux_x86_64.tar.gz
sudo mv act /usr/local/bin/
```

Check it:

```bash
act --version
```

```
act version 0.2.99
```

## Build the runner image once

An **image** is what a container starts from. The course builds its own, from `docker/runner`:

```bash
cd ~/learn_cicd
docker build -t cicd-runner:1 docker/runner
```

- `-t cicd-runner:1` gives the image its name.
- The image has Python 3.12, git, uv and the practice repo's packages already downloaded. So a job can run `uv sync --locked` without a network.
- It takes about 1 GB of disk space. Building it needs the internet.

## The .actrc file

The practice repo has a file named `.actrc`. act reads it as extra command line options:

```
-P ubuntu-latest=cicd-runner:1
--pull=false
--network none
--local-repository astral-sh/setup-uv@v10.4.2=.act/setup-uv
--rm
```

- `-P` says which image stands in for `ubuntu-latest`.
- `--pull=false`: use the image on your computer. Do not download it.
- `--network none`: the containers have no network. This line is the course's choice. act alone does not do it.
- `--local-repository`: use a small local stand-in for `setup-uv`. The image already has uv.
- `--rm`: remove the container after a failed job too.

A file inside a repo could ask act for risky things. So act ignores `--network` and `--local-repository` in a project's `.actrc`, unless you add `--trust-project-actrc`. It tells you:

```
level=warning msg="Ignoring \"--network none\" from .../.actrc: this flag is not allowed in a project .actrc. Set it in your user config or on the command line, or pass --trust-project-actrc."
```

Add `--trust-project-actrc` only for a repo you trust, after you have read its `.actrc`.

## List and run

Always run act at the top of the repo.

| Command | What it does |
|---|---|
| `act -l` | lists the jobs, and runs nothing |
| `act push` | runs the workflows that listen to `push` |
| `act pull_request` | runs the workflows that listen to `pull_request` |
| `-W <file>` | uses only this workflow file |
| `-j <job id>` | runs only this job (and the jobs it `needs`) |
| `-s NAME` | passes a secret |

## Worked example: a failing test

Build a practice repo with a bug in its Python code:

```bash
cd ~/learn_cicd
uv run cicd-lab act_first_run --variant bad_test
cd playground/act_first_run
```

The lab already has a `ci.yml`. That one belongs to the next exercise. For this example, create a second file, `.github/workflows/demo.yml`, with two jobs:

```yaml
name: Demo
on: push

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run ruff check .

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: astral-sh/setup-uv@v10.4.2
      - run: uv sync --locked
      - run: uv run pytest -q
```

List the jobs:

```bash
act -l --trust-project-actrc -W .github/workflows/demo.yml
```

```
Stage  Job ID  Job name  Workflow name  Workflow file  Events
0      lint    lint      Demo           demo.yml       push  
0      test    test      Demo           demo.yml       push  
```

Now run them:

```bash
act push --trust-project-actrc -W .github/workflows/demo.yml
echo $?
```

The output is long. These are some of its lines:

```
[Demo/lint] ⭐ Run Main uv run ruff check .
[Demo/test] ⭐ Run Main uv run pytest -q
[Demo/lint]   | All checks passed!
[Demo/lint]   ✅  Success - Main uv run ruff check . [214.26125ms]
[Demo/test]   | FAILED tests/test_clean.py::test_parse_price_reads_decimal_comma - ValueError: could not convert string to float: '12,5'
[Demo/test]   | 1 failed, 1 passed in 0.03s
[Demo/test]   ❌  Failure - Main uv run pytest -q [992.625958ms]
[Demo/lint] 🏁  Job succeeded
[Demo/test] 🏁  Job failed
Error: Job 'test' failed
1
```

How to read it:

- `[Demo/test]` is the workflow name and the job. Jobs run at the same time, so their lines are mixed.
- `⭐ Run` starts a step. `|` marks what the step printed.
- `✅  Success` and `❌  Failure` end a step.
- `🏁` ends a job.
- `echo $?` prints the **exit code** of the last command. `0` is success. Here it is `1`.

Start at the first `❌` and read the lines above it. The test reads the price `12,5`, and the code cannot. You may also see a warning about Apple M-series chips. The course image is built for your own computer, so you can ignore it.

## Fix and run again

Open `stays/clean.py` in the lab folder. In `parse_price`, change one line to:

```python
    price = float(raw.strip().replace(",", "."))
```

Do not commit. Run the same `act push` command again:

```
[Demo/test]   | 2 passed in 0.01s
[Demo/test]   ✅  Success - Main uv run pytest -q [791.559917ms]
[Demo/test] 🏁  Job succeeded
```

The exit code is now `0`. act copies the folder you are in, uncommitted changes included. It leaves out what `.gitignore` lists.

## The event and a secret

The first word after `act` is the **event**. A step with `if: github.event_name == 'push'` runs for `push` only.

A **secret** is a value such as a password or a token. Create `.github/workflows/token.yml`:

```yaml
name: Token
on: [push, pull_request]

jobs:
  hello:
    runs-on: ubuntu-latest
    steps:
      - if: github.event_name == 'push'
        env:
          WEATHER_KEY: ${{ secrets.WEATHER_KEY }}
        run: |
          echo "the key is $WEATHER_KEY"
          echo "it has ${#WEATHER_KEY} characters"
```

```bash
export WEATHER_KEY=abc-123
act push --trust-project-actrc -W .github/workflows/token.yml -j hello -s WEATHER_KEY
```

```
[Token/hello]   | the key is ***
[Token/hello]   | it has 7 characters
[Token/hello] 🏁  Job succeeded
```

- `-s WEATHER_KEY` gives the name only. act reads the value from the environment variable with that name. If there is none, act asks you to type it.
- act hides the value in its output as `***`.
- `-s WEATHER_KEY=abc-123` also works. Avoid it: your shell history keeps the value. The `export` line above is in your history too, so use it only for a practice value like this one.

Run the same command with `pull_request` in place of `push`. The step is skipped, nothing is printed, and the job still succeeds.

## Pass a value between jobs

Each job runs in its own container. A file that one job writes is **not** there in the next job. For a small value, such as a number or a version, use an **output**. Create `.github/workflows/release.yml`:

```yaml
name: Release
on: push

jobs:
  version:
    runs-on: ubuntu-latest
    outputs:
      tag: ${{ steps.pick.outputs.tag }}
    steps:
      - id: pick
        run: echo "tag=v1.2.0" >> "$GITHUB_OUTPUT"

  announce:
    needs: version
    runs-on: ubuntu-latest
    steps:
      - env:
          TAG: ${{ needs.version.outputs.tag }}
        run: echo "releasing $TAG"
```

The value moves in this order:

1. The step writes `tag=v1.2.0` to the file `$GITHUB_OUTPUT`. The step has an `id`.
2. The job `version` publishes it under `outputs`.
3. The job `announce` waits with `needs` and reads `needs.version.outputs.tag`.

```bash
act push --trust-project-actrc -W .github/workflows/release.yml
```

```
[Release/version]   ⚙  ::set-output:: tag=v1.2.0
[Release/version] 🏁  Job succeeded
[Release/announce]   | releasing v1.2.0
[Release/announce] 🏁  Job succeeded
```

## What act does not tell you

act is a copy of GitHub Actions, not the real thing.

- It does not check branch rules. It never asks GitHub whether a pull request may merge.
- It does not hold a job for an environment's approval.
- `ubuntu-latest` here is the course's small image. GitHub's runner image has many more tools.

Checked in GitHub's documentation in December 2026: branch protection, environment approvals and the tools on GitHub's runners.

A green run in act is a good sign. The run on GitHub is the one that counts.

## How to work on the exercises

1. Edit the file in `exercises/stage6/`.
2. From the course folder, run `uv run cicd-lab <id>`. It deletes and rebuilds `playground/<id>/` with your file in it.
3. `cd` into that folder and run act.
4. `cd ../..` to get back. Press `v` in `cicd-learn` to check.

## Common mistakes

- **Docker is not running.** act cannot start a container. Start Docker Desktop.
- **The image is not built.** Run the `docker build` command above.
- **You forgot `--trust-project-actrc`.** act then ignores two lines of `.actrc`: `--network none` and the local `setup-uv` stand-in.
- **You edited the file in `playground/`.** The next `cicd-lab` deletes it. Edit in `exercises/`.
- **You ran two act commands at once.** Containers are named after the workflow and the job, so the runs can get in each other's way. Run one at a time.
- **You expect a file from another job.** Use an output or an artifact.

Press `n` and do the exercise.
