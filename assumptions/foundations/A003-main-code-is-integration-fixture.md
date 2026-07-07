# A003 — `main.code` is the primary integration fixture

- **Status:** Active
- **Confidence:** High

## Assumption

`main.code` is the broadest maintained example of intended language composition, although focused tests remain better contracts for individual features.

## Evidence

- [`../../main.code`](../../main.code) exercises structs, methods, generics, inference, arrays, pointers, loops, and calls.
- [`../../main.py`](../../main.py) reads `main.code` directly.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)

## Used by

- [A004 — The language and compiler are experimental](A004-project-is-experimental.md)
- [A026 — `main.py` is the end-to-end smoke path](../runtime/A026-main-py-is-end-to-end-smoke-path.md)
- [A031 — `main.code` contains runtime-unreachable examples](../limitations/A031-main-code-has-unreachable-examples.md)

## Invalidation signals

- A different integration fixture or generated corpus becomes the primary entrypoint.
