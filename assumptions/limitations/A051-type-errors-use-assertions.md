# A051 — Type failures use assertions and exceptions

- **Status:** Active
- **Confidence:** High

## Assumption

The compiler currently reports most invalid programs through Python `assert`, `Exception`, `TypeError`, or `GenericInferenceError`, not through a unified diagnostic model.

## Evidence

- [`../../type_compiler.py`](../../type_compiler.py) uses assertions for most validation.
- [`../../generic_resolver.py`](../../generic_resolver.py) raises `GenericInferenceError`.

## Depends on

- [A004 — The language and compiler are experimental](../foundations/A004-project-is-experimental.md)

## Used by

- None.

## Invalidation signals

- A typed diagnostic/result system replaces exceptions and assertions.
