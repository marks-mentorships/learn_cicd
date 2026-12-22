# Read a red run, and keep red runs red

A check is useful only if it turns red when the code is broken.

## Read a log from the bottom

Open the red step on GitHub and start at the last lines:

1. **The exit code.** `Process completed with exit code 1.`
2. **The output** above it: what the tool complained about.
3. **The command** at the top of the step: what ran.

This is the end of a failing test run in the stays repo:

```text
E       ValueError: could not convert string to float: '12,5'

stays/clean.py:16: ValueError
=========================== short test summary info ============================
FAILED tests/test_clean.py::test_parse_price_reads_decimal_comma - ValueError...
========================= 1 failed, 1 passed in 0.06s ==========================
```

The summary names the test and the error. The line `stays/clean.py:16` names the file and the line.

## The exit code decides

Every command leaves a number behind. **0 means success**, anything else means failure. A step fails when its command ends with a number other than 0. The later steps of that job are then skipped.

## Two settings that turn red into green

- `command || true` runs `true` when the command fails. `true` always succeeds, so the step succeeds.
- `continue-on-error: true` lets the job carry on and succeed although the step failed.

```yaml
      - run: uv run pytest || true

      - run: uv run pytest
        continue-on-error: true
```

In both cases the log still shows the errors, but the check is green. Few people open the log of a green check.

## Pipes can lose a failure

`tee` shows output and also writes it to a file:

```text
uv run pytest | tee test-report.txt
```

A pipe returns the exit code of its **last** command. That is `tee`, and `tee` succeeds. The option **pipefail** changes this: the pipe fails if any command in it fails.

![The same failing pytest piped into tee gives a step that reports 0 without pipefail and 1 with pipefail.](../../images/stage4/honest_failures/two_pipes.png)

GitHub runs a `run:` step on Linux like this:

| In the step | GitHub uses | pipefail |
|---|---|---|
| no `shell:` line | `bash -e` | off |
| `shell: bash` | `bash --noprofile --norc -eo pipefail` | on |

`-e` stops the script at the first failing command. It does not look inside a pipe. (Checked in the GitHub documentation on 22 December 2026.)

## Worked example

One failing test, three settings. Put the step's command in a file, then run the file as GitHub would:

```bash
uv run cicd-lab honest_checks --variant bad_test
cd playground/honest_checks

echo 'uv run pytest' > plain.sh
echo 'uv run pytest | tee test-report.txt' > pipe.sh

bash -e plain.sh; echo $?
bash -e pipe.sh; echo $?
bash -eo pipefail pipe.sh; echo $?
```

`cicd-lab` builds a copy of the repo, and `--variant bad_test` puts a bug in it. The last line each `bash` command prints is its exit code:

| Setting | Command in the step | Exit code |
|---|---|---|
| plain | `uv run pytest` | 1 |
| pipe, no `shell:` | `uv run pytest` piped into `tee` | **0** |
| pipe, `shell: bash` | `uv run pytest` piped into `tee` | 1 |

The test failed all three times. One setting hid it.

Your terminal behaves the same way. `(pytest | tee test-report.txt); echo $?` prints `0` although the test failed, unless your shell has pipefail switched on.

## `if: always()`: run even after a failure

A failed step normally skips the steps after it. A report is most useful when the check failed, so the upload step needs a condition:

```yaml
      - uses: actions/upload-artifact@v7
        if: always()
        with:
          name: lint-report
          path: lint-report.txt
```

An **artifact** is a file that a run keeps so you can download it later.

`if: always()` is right for uploading a report. It is wrong for a deploy, which must not run after a failed test. It does not change the result of the job: the failed step still makes it red.

## Common mistakes

- Adding `|| true` to get a green check "for now".
- Piping into `tee` without `shell: bash`.
- Uploading the report without `if: always()`, so there is no report when you need it.

Press `n` and do the exercise.
