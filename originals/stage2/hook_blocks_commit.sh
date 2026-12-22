# Exercise: Watch a hook stop a commit
#
# Goal: write the commands that install the hook, and that fix the commit it stops.
#
# This script runs in a repo that has a ruff hook in .pre-commit-config.yaml,
# but nobody ran the install step in this clone. Fill in the two TODOs.
# Do not use --no-verify or SKIP.
#
# Try it:
#     uv run cicd-lab hook_blocks_commit
#     cd playground/hook_blocks_commit && bash try_hook.sh; git log --oneline
# Check it: press v in cicd-learn.

set -e

# TODO 1: install the hook in this clone

printf 'import os\n\n\ndef greet(name):\n    return f"xin chao {name}"\n' > stays/greet.py
git add stays/greet.py
if git commit -m "Add greeting"; then
    echo "the commit went through"
else
    echo "the hook stopped the commit"
    # TODO 2: let ruff fix the file, stage it, and commit with the same message
fi
