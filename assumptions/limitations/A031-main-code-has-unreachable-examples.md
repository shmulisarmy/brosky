# A031 — `main.code` contains runtime-unreachable examples

- **Status:** Active
- **Confidence:** High

## Assumption

Statements after an early `return` in `main.code` remain useful parsing, resolution, and lowering examples even though the VM should not execute them.

## Evidence

- [`../../main.code`](../../main.code) contains a `return;` before many later examples in `main`.
- Compiler passes still traverse the complete function body.

## Depends on

- [A003 — `main.code` is the primary integration fixture](../foundations/A003-main-code-is-integration-fixture.md)
- [A004 — The language and compiler are experimental](../foundations/A004-project-is-experimental.md)

## Used by

- [A026 — `main.py` is the end-to-end smoke path](../runtime/A026-main-py-is-end-to-end-smoke-path.md)
- [A052 — Dead code remains in later compiler passes](A052-dead-code-is-not-eliminated.md)

## Invalidation signals

- Dead-code elimination removes later examples before they exercise the compiler, or examples are moved into dedicated fixtures.
