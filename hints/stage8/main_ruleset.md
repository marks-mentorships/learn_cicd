## Hint 1

Two values change at the top, two rules are missing, and two parameters of the pull request rule change.

## Hint 2

A force push is a push that is not a fast-forward, and the rule is named after that. The checks rule has two parameters: a list of checks, each with a `context`, and `strict_required_status_checks_policy`.

## Hint 3

```yaml
  - type: non_fast_forward
  - type: required_status_checks
    parameters:
      strict_required_status_checks_policy: true
      required_status_checks:
        - context: ci-ok
```

Also set `enforcement: active`, `include: ["~DEFAULT_BRANCH"]`, one approval, and `dismiss_stale_reviews_on_push: true`.
