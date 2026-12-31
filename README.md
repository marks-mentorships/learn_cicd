# Learn CI/CD for data projects

An interactive course that runs in your terminal. You take a small data repo and give it automated checks, one at a time: linters for Python and SQL, pre-commit hooks, tests, GitHub Actions workflows, `dbt build` on every pull request, releases, and a deploy that cannot put a broken table in front of readers.

It works on **Mac** (zsh) and on **Windows through WSL** (Ubuntu, bash).

## Who it is for

You want a job as a data analyst, analytics engineer or data engineer, and you want your repos to look like the ones at work. You know the basics of the terminal, git and GitHub, SQL, Python and Docker. You do not need to know dbt: the course explains the part it uses.

## What you will be able to do

- Read an exit code and know what CI does with it
- Lint Python with ruff and dbt models with sqlfluff
- Stop bad commits with pre-commit hooks
- Write tests that fail when the code is wrong
- Write GitHub Actions workflows: triggers, jobs, a matrix, caches, secrets, artifacts
- Find a check that can never fail, and fix it
- Run workflows on your own computer with act
- Build a dbt project in CI, and build only the models that changed
- Protect `main`, choose a version number, and publish from a tag
- Deploy in a way that can fail safely

You do not push anything to GitHub in this course. Every check runs on your computer.

## What you need

| Tool | Why | Check |
| --- | --- | --- |
| git | The exercises build small repos | `git --version` |
| uv | Installs Python 3.12 or newer and the course's tools | `uv --version` |
| Docker and act | Only for the 3 exercises of Stage 6 | `docker version`, `act --version` |

ruff, sqlfluff, pytest, pre-commit, dbt with DuckDB, and actionlint come with the course.

No Docker? You can skip the exercises of Stage 6 with `s`. The other stages do not need them.

## Start

Type each command, then press **Enter**. On Windows, do this in Ubuntu (WSL), not in PowerShell.

```bash
cd ~
git clone https://github.com/marks-mentorships/learn_cicd.git
cd learn_cicd
uv sync
source .venv/bin/activate
cicd-learn doctor
cicd-learn
```

`doctor` checks that your computer has what the course needs. It does not look for Docker and act, which only Stage 6 needs.

When you come back later:

```bash
cd ~/learn_cicd
source .venv/bin/activate
cicd-learn
```

The course remembers where you stopped.

### For Stage 6: act and the runner image

**Mac:** `brew install act`

**WSL** (most PCs; on an ARM PC, use the file that ends in `arm64`):

```bash
mkdir -p /tmp/act && cd /tmp/act
curl -LO https://github.com/nektos/act/releases/download/v0.2.99/act_Linux_x86_64.tar.gz
tar xzf act_Linux_x86_64.tar.gz
sudo mv act /usr/local/bin/
```

Then build the image once. It takes about 1 GB of disk space.

```bash
cd ~/learn_cicd
docker build -t cicd-runner:1 docker/runner
```

## How it works

Keep two terminal tabs open. The course runs in the first. You work in the second.

1. Press `l` to read the lesson in your browser.
2. Open the exercise file in your editor. The task is at the top of the file.
3. Press `v` to check your work. Press `h` for a hint.
4. When it passes, `cicd-learn list` shows it as done. Press `n` to go on.

Each exercise is one file. To see it at work inside the practice repo, build that repo and look around:

```bash
uv run cicd-lab first_workflow
cd playground/first_workflow
```

`cicd-lab` builds the folder again each time. Edit the file in `exercises/`, not the copy in `playground/`.

| Key | Action |
| --- | --- |
| `l` | Open the lesson |
| `v` | Check your work |
| `h` | Show the hints |
| `n` | Next item (an exercise must pass first) |
| `s` | Skip this exercise |
| `p` | Previous item |
| `x` | Put this exercise file back as it was. Your changes to it are lost |
| `r` | Forget all progress and go back to the first item |
| `c` | Open the whole curriculum in your browser |
| `q` | Quit |

## Study with an AI tutor

If you use an AI coding agent (Claude Code, Codex, Copilot, Cursor or Gemini CLI), the course has a tutor for it. Open the agent in the course folder and type:

```
tutor me
```

- The tutor asks a few questions to see what you already know. Then it teaches with one question at a time.
- Say `I'm stuck` when an exercise does not pass. The tutor checks your file with the course's own check and helps you find the mistake. It does not hand you the solution.
- Say `resume` next time. The tutor keeps your skill map in `tutor-state.md`, a private file that git ignores.
- Say `just tell me` if you want the answer to one question anyway.

You do not need an agent for the course. Everything works without one.

## Stages

10 stages, 20 lessons, 37 exercises, and a quiz at the end of each stage.

| Stage | Lessons | Exercises | What you do |
| --- | --- | --- | --- |
| 0 Setup and orientation | 2 | 2 | Check your tools, read exit codes |
| 1 Linting Python and SQL | 2 | 4 | ruff, sqlfluff, and their settings |
| 2 Pre-commit hooks | 2 | 4 | Stop a bad commit before it happens |
| 3 Tests for data code | 2 | 4 | pytest, a query test, slow tests |
| 4 Anatomy of a workflow | 3 | 4 | Triggers, steps, actionlint, checks that cannot fail |
| 5 Jobs, caches, secrets and artifacts | 2 | 5 | Parallel jobs, a matrix, a secret for one step |
| 6 Run workflows with act | 1 | 3 | Real runs in Docker |
| 7 dbt in CI | 2 | 5 | A CI target, data tests, build only what changed |
| 8 Branch rules and releases | 2 | 3 | Rules for `main`, versions, tags |
| 9 Deploy | 2 | 3 | A safe deploy, and the whole pipeline |

## Where it fits

1. [Terminal](https://github.com/marks-mentorships/learn_terminal)
2. [Git and GitHub](https://github.com/marks-mentorships/learn_git_github)
3. SQL
4. Python
5. Docker
6. The tool courses, in any order, such as [Snowflake](https://github.com/marks-mentorships/learn_snowflake) and [AI agents](https://github.com/marks-mentorships/learn_ai_agents). **This is one of them.**
7. The capstone, where you put everything together

Courses without a link are part of the same series. See [marks-mentorships on GitHub](https://github.com/marks-mentorships) for the ones that are out.

## For contributors

The course runs on [learn_engine](https://github.com/marks-mentorships/learn_engine). [CLAUDE.md](CLAUDE.md) is the authoring guide. [SPEC.md](SPEC.md) is the design: every item, its task, its check and its solution.
