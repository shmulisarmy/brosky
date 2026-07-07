# A035 — Top-level declaration names are unique

- **Status:** Active
- **Confidence:** High

## Assumption

The program dictionary has one declaration per top-level symbol name, and duplicate names are parse errors.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) checks `if decl.name in program` before insertion.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)

## Used by

- [A036 — Methods are flattened with synthetic `this`](A036-methods-flatten-with-this.md)
- [A024 — Concrete function addresses are unique](../runtime/A024-function-addresses-are-unique.md)

## Invalidation signals

- Overloads or namespaces allow multiple declarations with one name.
