# A036 — Methods are flattened with synthetic `this`

- **Status:** Active
- **Confidence:** High

## Assumption

Struct methods become ordinary program functions named with a `Struct.method` key and receive a synthetic first parameter named `this`.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) inserts `this` and adds each method under `f"{decl.name}.{method.name}"`.

## Depends on

- [A035 — Top-level declaration names are unique](A035-top-level-names-are-unique.md)

## Used by

- None.

## Invalidation signals

- Methods receive a dedicated dispatch representation.
