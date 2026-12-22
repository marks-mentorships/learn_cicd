set -e
version="1.4.0"

uv version "$version"

python - <<EOF
from pathlib import Path
log = Path("CHANGELOG.md")
log.write_text(log.read_text().replace("## Unreleased", "## $version"))
EOF

git add pyproject.toml uv.lock CHANGELOG.md
git commit -m "Release $version"
git tag -a "v$version" -m "Release $version"
