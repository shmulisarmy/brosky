# A009 — Identifier nodes carry lexical type resolution

- **Status:** Active
- **Confidence:** High

## Assumption

Once resolved, each identifier occurrence carries the type from its lexical environment so later passes do not search unrelated scopes by name.

## Evidence

- [`../../ast_nodes.py`](../../ast_nodes.py) defines `Identifier.resolved_type`.
- [`../../generic_resolver.py`](../../generic_resolver.py) assigns it from `var_types`.
- [`../../type_compiler.py`](../../type_compiler.py) consults it first.

## Depends on

- [A007 — AST and IR dataclasses are structural contracts](A007-dataclasses-are-structural-contracts.md)
- [A028 — Lexical scope support is incomplete](../limitations/A028-lexical-scope-is-incomplete.md)
- [A038 — Block expressions yield through final `<<`](A038-block-values-use-final-pass.md)
- [A039 — Variable declarations carry explicit types](A039-variable-types-are-explicit.md)

## Used by

- [A012 — Ordinary calls to generic functions are rewritten](../generics/A012-ordinary-generic-calls-are-rewritten.md)

## Invalidation signals

- A symbol-table object replaces annotations on identifier nodes.
