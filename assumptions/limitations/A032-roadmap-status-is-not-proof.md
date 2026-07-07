# A032 — Roadmap status is not proof of implementation

- **Status:** Active
- **Confidence:** High

## Assumption

An item in `Done` is a project claim that still requires source, tests, and integration evidence before being treated as complete.

## Evidence

- [`../../TODO.md`](../../TODO.md) is manually maintained.
- The codebase has historically contained partially implemented features and drifting tests.

## Depends on

- [A004 — The language and compiler are experimental](../foundations/A004-project-is-experimental.md)
- [A005 — Tests encode intended behavior](../foundations/A005-tests-encode-intended-behavior.md)

## Used by

- None.

## Invalidation signals

- Roadmap status becomes generated from mandatory verification gates.
