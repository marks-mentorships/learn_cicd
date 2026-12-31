@AGENTS.md

Everything below is the authoring guide: it applies only when a maintainer asks you to change the course itself, not when you help a learner.

# learn_cicd: authoring guide

An interactive, rustlings-style CLI course (`cicd-learn`) on CI/CD for data projects. It runs on **Mac** (zsh) and on **Windows through WSL** (Ubuntu, bash). Learners know the terminal, [git and GitHub](https://github.com/marks-mentorships/learn_git_github), SQL, Python and Docker at beginner level. Do not teach those again. Explain dbt where the course uses it.

The course runs on the shared engine (`learn_engine`). This repo holds only content, `fixtures/`, `verifier/` and a short `cli/main.py`. The clone lives at `~/learn_cicd`.

[SPEC.md](SPEC.md) has the design of every item: goal, outline, task, scaffold, solution, check, hints and quiz topics. Read your stage there before you write. Its code blocks are already unpacked: the files in the repo are the source now. Do not run its unpack script again. Words are defined in [GLOSSARY.md](GLOSSARY.md).

## Files for one item

| What | Path |
|---|---|
| Lesson page | `lessons/stageN/<id>.md` and its built `.html` |
| Exercise file | `exercises/stageN/<id>.<ext>`: the task in comments, then the scaffold |
| Original | `originals/stageN/<id>.<ext>`: byte for byte the same; `reset` restores it |
| Solution | `solutions/stageN/<id>.<ext>`: the smoke test copies it over the exercise |
| Check | `repo_checks` on the item in `curriculum.yaml` |
| Hints | `hints/stageN/<id>.md`: exactly 3 `## Hint N` sections |
| Quiz | `quiz/stageN.yaml`, attached to the stage's last item |
| Drawing | `drawings/src/stageN/<lesson id>/<name>.js` and its built `images/stageN/<lesson id>/<name>.png` |

An exercise's `lesson:` points at the page that teaches it. One page serves several exercises. An `id` never changes: `progress.txt` stores it.

## Writing style

- Short, plain sentences. Active voice. One idea per sentence. Bold a term the first time you define it.
- Show the command, then say what each part does in a short list.
- Show real output. Build the repo with `cicd-lab`, run the command, and paste what you see. Never type a result by hand.
- Where Mac and WSL differ, write both, as `**Mac:** ...` and `**WSL:** ...` lines.
- No filler words, no hype, no em dashes.
- The company is a small homestay booking app in Hanoi. The people are **Linh** (founder), **Tuan** (engineer), **An** (analyst, the main character), **Hoa** (marketing) and **Bao** (sales). Use the numbers in SPEC.md, such as booking 44 and the city `Hanio`.
- Say **check** for anything that ends green or red, **workflow** for the file, **run** for one execution, **job** and **step** as GitHub does. Do not call a workflow a pipeline, except in the last stage where all the parts come together.

**Lesson page:** `# Title`, short `##` sections, the diagram next to the text it explains, a worked example with output, `## Common mistakes`, and a last line: `Press \`n\` and do the exercise.` or `Press \`n\` to move on.`

**Exercise file:** `Exercise: <title>`, `Goal:`, the numbered task, `Try it:` with commands that work from the course folder, and `Check it:`. Keep comment lines under 80 characters: sqlfluff also checks comments.

**Hints:** Hint 1 says where to look. Hint 2 names the tool or the key. Hint 3 gives the decisive lines.

## The practice repo

`fixtures/stays/` is a complete small data repo: `stays/` (Python), `tests/`, `scripts/`, `warehouse/` (dbt on DuckDB). The verifier copies it to a temporary folder, adds the learner's file at `target`, commits, and runs the rules.

- The repo itself must always be green: `ruff check .`, `ruff format --check .`, `pytest`, `sqlfluff lint warehouse/models`, and `dbt build` in `warehouse/`. Run all five after any change there.
- Its CSV files come from `python fixtures/make_data.py`. Do not edit them by hand.
- A **variant** is a folder in `fixtures/variants/` that is copied over the repo. Use one to plant a mistake. Plant one mistake per variant.
- After a change to `fixtures/stays/pyproject.toml`: `uv lock` there, copy both files to `docker/runner/`, and build the image again.
- Do not put a `.sqlfluff`, a `.pre-commit-config.yaml` or a `[tool.ruff]` table at the top of this repo. Tools look in parent folders, and `playground/` is inside it.

`uv run cicd-lab <id> [--variant NAME]` builds the same repo in `playground/<id>/`.

## Check rules

The rule types and their fields are listed at the top of `verifier/repo.py`.

- Every exercise fails on its untouched scaffold and passes with its solution.
- Check what the file does, not how it is written. Use `workflow`, `triggers`, `command` and `query` first. Use `data` and `step` for what cannot be run here (a cache key, `environment`, `permissions`). Use `text` last.
- For every check that the learner builds, add one rule on the good repo (green) and one on a broken variant (red). A check that is never red proves nothing.
- Every rule has a `name` in plain words. Add a `message` when the output alone does not say how to fix it. A regex with special characters also needs `wants`, the plain words that the learner sees in its place. Neither may give the answer away.
- Match exit codes and stable words in a tool's output, not whole lines. If you match output, run the tool and copy it.
- Rules without `variant:` share one repo, in order. `variant:`, `workflow` and `act` rules get a fresh one.
- The offline runner knows only what the course uses (see the top of `verifier/workflow.py`). If you add an action or an expression, teach it to the runner and compare the result with act.
- The offline runner hides `uv` until setup-uv ran, and hides ruff, pytest, dbt and the like outside `uv run`. Start a script that needs them with `uv run bash <script>`.
- YAML reads the key `on` as `true`. `load_workflow` puts it back. Do not parse a workflow another way.
- No rule may call GitHub, a cloud service or any other network address. `fixtures/bin/gh` stands in for `gh`.

## Tool facts that are easy to get wrong

- setup-uv has no `v10` tag. Write `astral-sh/setup-uv@v10.4.2`.
- sqlfluff's tags have no `v`; ruff-pre-commit's do.
- pre-commit now calls `language: system` `unsupported`.
- Without `shell:`, GitHub runs `bash -e`, so a pipe hides a failure. `shell: bash` adds pipefail.
- A job skipped by `if:` counts as success. A workflow skipped by a path filter leaves a required check pending.
- setup-uv already caches uv's downloads on GitHub's runners. Do not add a second cache for them.
- An artifact with one file holds the file without its folder.
- dbt data tests take their arguments under `arguments:`.
- dbt v2 is the default for new installs. The course pins `dbt-core==1.12.8`.
- actionlint does not know the inputs of the newest action versions, so it misses typos in `with:`.
- act reads all of `.actrc` only with `--trust-project-actrc`.

Check GitHub's behaviour in its documentation, and say in the lesson when you checked it.

## Quizzes

One file per stage, 8 to 12 questions: `multiple_choice` with options `a` to `d` or True/False, an `explanation`, and a `related_item` that names an item id from this stage. SPEC.md lists the topics.

- The correct option must not be the longest one.
- Spread the correct answers across a, b, c and d.
- The engine shuffles the options. In an explanation, name what an option says. Never refer to it by letter or position, and never write "all of the above".

## Building lessons and drawings

Run every command from the course folder.

**A lesson page.** The Markdown source is `lessons/stageN/<id>.md`. The `.html` is built next to it. Commit both. Never edit the `.html` by hand.

```bash
uv run python build_lessons.py lessons/stageN/<id>.md    # one page; no path builds every page
```

Name your pages in the command. Building everything also rewrites the pages of other stages.

**A drawing.** One script makes one picture. The folder is the id of the lesson that shows it. `<name>` is lower case with underscores.

| What | Path |
|---|---|
| Script | `drawings/src/stageN/<lesson id>/<name>.js` |
| Picture | `images/stageN/<lesson id>/<name>.png` |
| In the lesson | `![What the picture says.](../../images/stageN/<lesson id>/<name>.png)` |

```bash
~/.nvm/versions/node/v22.23.2/bin/node drawings/render.mjs drawings/src/stageN/<lesson id>/<name>.js
```

Use Node 22. Always name your file: without one, the command renders every drawing. [drawings/README.md](drawings/README.md) has the one-time install.

The script starts with three comment lines, then the drawing code:

```js
// size: 2000x1100
// out: images/stage0/welcome/change_path.png
// Reader gets: <one sentence: what the reader understands at a glance>
```

The helpers are defined at the top of `drawings/render.mjs`: `rect ell line curve arrow highlight text lines cyl frame person signature`, and the colours `INK GREY BLUE VIOLET`. `drawings/src/stage0/welcome/change_path.js` is a small example.

**Style.**

- Ink on white, drawn with rough.js, handwriting for every word. Lower case, except names, code and file names.
- 2000 wide, 900 to 1450 tall. Lessons show the picture at about 812 pixels, so text is 34 or bigger, and code 36 to 44.
- At most one violet `highlight()`, behind the thing to see first. Call it before the ink on top of it.
- At most one `BLUE` accent: one arrow, with its label.
- Real data, not icons: file names, commands, output and numbers from the practice repo. No logos.
- End with `signature()`. Keep the bottom right corner free for it.
- The alt text says what the picture shows, in one sentence.
- Open every picture. Check for cut-off text, overlaps and wrong data.

Each lesson in SPEC.md names one diagram to draw.

## Links

Link only to public repos under https://github.com/marks-mentorships/. The dbt, Airflow and Spark courses are private: do not link to them.

## Tests

```bash
uv run pytest -q -rs tests                # solutions pass, scaffolds fail; 5 to 15 minutes
uv run pytest -q -rs 'tests/test_engine_smoke.py::test_exercise[<item id>]'   # one exercise
uv run cicd-learn lint                    # curriculum and files agree
```

The tests work in a temporary copy, so they never change your files or `progress.txt`. Do not copy a solution into `exercises/` to try it.

The 3 exercises of Stage 6 need act, Docker and the image `cicd-runner:1` (see the README). Without them the tests skip these exercises and say why. Look for `SKIPPED` before you call Stage 6 tested. CI skips them too.

## Rules for agents working in parallel

- Touch only your own stage's files: `lessons/stageN/`, `exercises/stageN/`, `originals/stageN/`, `solutions/stageN/`, `hints/stageN/`, `quiz/stageN.yaml` and its images.
- Do not edit `curriculum.yaml`, `cli/`, `verifier/`, `fixtures/` or `tests/`. If something there is wrong, say so in your report.
- Do not commit or push unless your task says so.
- Run only one act command at a time on a computer. act names its containers after the workflow and the job, so two runs can remove each other's container. This covers the Stage 6 tests, the full test run and `act` in a lab folder.
- `cicd-lab <id>` deletes and rebuilds `playground/<id>/`. Build only the ids of your own stage.
- Do not run tools inside `fixtures/stays/`. Build a lab folder and run them there.
