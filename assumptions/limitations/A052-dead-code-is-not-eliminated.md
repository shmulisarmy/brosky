# A052 — Dead code remains in later compiler passes

- **Status:** Active
- **Confidence:** High

## Assumption

Statements after unconditional returns remain in the AST and are still visited by resolution, analysis, and lowering; no dead-code-elimination pass removes them.

## Evidence

- [`../../main.code`](../../main.code) contains examples after `return;`.
- [`../../generate_ir.py`](../../generate_ir.py) lowers every statement in a block without stopping at return.

## Depends on

- [A002 — The compiler is an ordered pass pipeline](../foundations/A002-compiler-is-ordered-pass-pipeline.md)
- [A031 — `main.code` contains runtime-unreachable examples](A031-main-code-has-unreachable-examples.md)

## Used by

- None.

## Invalidation signals

- Control-flow analysis removes or rejects unreachable statements.
