## Hint 1

The news is a new model and a faster build. Nobody has to change anything. That is the middle number.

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
