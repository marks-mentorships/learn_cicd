## Hint 1

The two actions are `actions/upload-artifact@v7` and `actions/download-artifact@v8`. The name must be the same in both.

## Hint 2

An artifact with one file holds only that file, without its folder. So the download needs `path: warehouse` to put it back where the script looks.

## Hint 3

In `build`:

```yaml
      - uses: actions/upload-artifact@v7
        with:
          name: warehouse
          path: warehouse/stays.duckdb
          if-no-files-found: error
```

In `report`, add `needs: build` and:

```yaml
      - uses: actions/download-artifact@v8
        with:
          name: warehouse
          path: warehouse
```
