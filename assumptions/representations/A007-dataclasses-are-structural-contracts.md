# A007 — AST and IR dataclasses are structural contracts

- **Status:** Active
- **Confidence:** High

## Assumption

Dataclass type, field names, field order, and equality behavior are public contracts between passes and tests.

## Evidence

- [`../../ast_nodes.py`](../../ast_nodes.py) defines the AST entirely as dataclasses and unions.
- [`../../ir_nodes.py`](../../ir_nodes.py) defines instructions as dataclasses.
- Tests compare complete dataclass values.

## Depends on

- [A001 — Live code is the behavioral source of truth](../foundations/A001-live-code-is-source-of-truth.md)

## Used by

- [A008 — Types are recursive constructor trees](A008-types-are-recursive-constructor-trees.md)
- [A009 — Identifier nodes carry lexical type resolution](A009-identifiers-carry-lexical-types.md)
- [A012 — Ordinary calls to generic functions are rewritten](../generics/A012-ordinary-generic-calls-are-rewritten.md)
- [A019 — IR stages have distinct responsibilities](A019-ir-stages-are-distinct.md)
- [A028 — Lexical scope support is incomplete](../limitations/A028-lexical-scope-is-incomplete.md)
- [A038 — Block expressions yield through final `<<`](A038-block-values-use-final-pass.md)

## Invalidation signals

- Representations become opaque classes, dictionaries, or generated schemas with different equality semantics.
