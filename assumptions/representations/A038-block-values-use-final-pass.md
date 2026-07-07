# A038 — Block expressions yield through final `<<`

- **Status:** Active
- **Confidence:** High

## Assumption

An expression-valued block yields the expression wrapped by its final `PassValueFromBlock`; ordinary final expressions do not implicitly become block values.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) parses `<<` into `PassValueFromBlock`.
- [`../../type_compiler.py`](../../type_compiler.py) expects a final `PassValueFromBlock` for block typing.

## Depends on

- [A007 — AST and IR dataclasses are structural contracts](A007-dataclasses-are-structural-contracts.md)

## Used by

- [A009 — Identifier nodes carry lexical type resolution](A009-identifiers-carry-lexical-types.md)

## Invalidation signals

- Blocks adopt implicit tail expressions or explicit `yield`.
