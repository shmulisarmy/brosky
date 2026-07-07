# A004 — The language and compiler are experimental

- **Status:** Active
- **Confidence:** High

## Assumption

Incomplete semantics, exploratory diagnostics, and representation changes are expected; apparent syntax support does not guarantee complete runtime support.

## Evidence

- [`../../TODO.md`](../../TODO.md) lists core unfinished language semantics.
- [`../../main.code`](../../main.code) combines demonstrations and experiments.
- Several compiler modules still contain diagnostic output.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)
- [A003 — `main.code` is the primary integration fixture](A003-main-code-is-integration-fixture.md)

## Used by

- [A028 — Lexical scope support is incomplete](../limitations/A028-lexical-scope-is-incomplete.md)
- [A031 — `main.code` contains runtime-unreachable examples](../limitations/A031-main-code-has-unreachable-examples.md)
- [A032 — Roadmap status is not proof of implementation](../limitations/A032-roadmap-status-is-not-proof.md)
- [A039 — Variable declarations carry explicit types](../representations/A039-variable-types-are-explicit.md)
- [A051 — Type failures use assertions and exceptions](../limitations/A051-type-errors-use-assertions.md)

## Invalidation signals

- The project declares a stable language version with compatibility guarantees.
