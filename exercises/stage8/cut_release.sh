# Exercise: Cut a release
#
# Goal: release what is in the repo.
#
# The current version is 1.3.0. CHANGELOG.md has a section "## Unreleased" with
# the news since then. Read it: is the next version a major, a minor or a patch?
#
# Write the commands that:
#   1. set the new version with `uv version` (it also updates uv.lock)
#   2. replace the heading "## Unreleased" with the new version, for example
#      "## 9.9.9" (the line `python - <<EOF` below shows one way)
#   3. commit everything with the message: Release <version>
#   4. create the annotated tag v<version> on that commit
#
# Try it:
#     uv run cicd-lab cut_release
#     cd playground/cut_release && cat CHANGELOG.md && bash release.sh && git log --oneline --decorate
# Check it: press v in cicd-learn.

set -e
version="1.3.0"  # TODO: the next version

# TODO: set the version in pyproject.toml

python - <<EOF
from pathlib import Path
log = Path("CHANGELOG.md")
log.write_text(log.read_text().replace("## Unreleased", "## $version"))
EOF

# TODO: commit and tag
