# A006 — The repository virtual environment is authoritative

- **Status:** Active
- **Confidence:** High

## Assumption

Validation should run with `./venv/bin/python`, because that interpreter owns the repository’s installed dependencies.

## Evidence

- [`../../project-rc.sh`](../../project-rc.sh) defines `run_tests` using `./venv/bin/python`.
- Source imports `typeguard`, which may not exist in a system interpreter.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)

## Used by

- [A005 — Tests encode intended behavior](A005-tests-encode-intended-behavior.md)
- [A026 — `main.py` is the end-to-end smoke path](../runtime/A026-main-py-is-end-to-end-smoke-path.md)

## Invalidation signals

- Dependency management moves to a different documented runtime.
