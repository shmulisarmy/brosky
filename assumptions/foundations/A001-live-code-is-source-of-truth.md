# A001 — Live code is the behavioral source of truth

- **Status:** Active
- **Confidence:** High

## Assumption

Current behavior must be inferred from the live Python source, Brosky source, tests, and runtime output rather than from old notes or intended design alone.

## Evidence

- [`../../main.py`](../../main.py) executes the current pipeline.
- [`../../tests/`](../../tests/) captures current executable expectations.
- [`../../TODO.md`](../../TODO.md) describes intent but does not execute.

## Depends on

- None.

## Used by

- [A002 — The compiler is an ordered pass pipeline](A002-compiler-is-ordered-pass-pipeline.md)
- [A003 — `main.code` is the primary integration fixture](A003-main-code-is-integration-fixture.md)
- [A004 — The language and compiler are experimental](A004-project-is-experimental.md)
- [A005 — Tests encode intended behavior](A005-tests-encode-intended-behavior.md)
- [A006 — The repository virtual environment is authoritative](A006-venv-python-is-authoritative.md)
- [A033 — Generic-call resolution is a separate post-parse step](A033-generic-call-resolution-is-post-parse.md)
- [A034 — Semicolons and newlines are statement separators](A034-semicolons-and-newlines-separate-statements.md)
- [A035 — Top-level declaration names are unique](A035-top-level-names-are-unique.md)
- [A007 — AST and IR dataclasses are structural contracts](../representations/A007-dataclasses-are-structural-contracts.md)
- [A029 — Builtin behavior spans multiple modules](../runtime/A029-builtins-span-modules.md)
- [A030 — Module-level caches and heaps are shared state](../limitations/A030-module-state-is-shared.md)

## Invalidation signals

- A generated specification becomes authoritative and is enforced automatically.
- Runtime behavior is moved out of this repository.
