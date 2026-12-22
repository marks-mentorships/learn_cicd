## Hint 1

Read the news under `## Unreleased`. Must a reader of the tables change anything? Is something new, or only fixed?

## Hint 2

`uv version 1.4.0` changes two files. Stage them together with the changelog. An annotated tag needs `-a` and a message.

## Hint 3

```bash
version="1.4.0"
uv version "$version"
# ... the changelog step ...
git add pyproject.toml uv.lock CHANGELOG.md
git commit -m "Release $version"
git tag -a "v$version" -m "Release $version"
```
