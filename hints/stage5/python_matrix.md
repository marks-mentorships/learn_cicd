## Hint 1

The matrix goes under `strategy:`, at the same level as `runs-on` and `steps`.

## Hint 2

Inside the job, the current version is `${{ matrix.python-version }}`. Pass it with a `with:` block under setup-uv. The setting that stops the other runs is `fail-fast`, and it is on by default.

## Hint 3

```yaml
    strategy:
      fail-fast: false
      matrix:
        python-version: ["3.12", "3.13", "3.14"]
```

```yaml
      - uses: astral-sh/setup-uv@v10.4.2
        with:
          python-version: ${{ matrix.python-version }}
```
