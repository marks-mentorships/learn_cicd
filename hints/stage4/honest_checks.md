## Hint 1

Look for what each check does with a failure. One replaces it, one ignores it, one loses it in a pipe.

## Hint 2

`tee` always succeeds. Bash can be told to report the failure of any command in a pipe, and GitHub does that when you name the shell yourself.

## Hint 3

Remove `|| true` and `continue-on-error: true`. Add `shell: bash` to the test step (it turns on pipefail), and add `if: always()` to the upload step.
