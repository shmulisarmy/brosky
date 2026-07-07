# A028 — Lexical scope support is incomplete

- **Status:** Active
- **Confidence:** High

## Assumption

The resolver tracks nested environments and annotates identifier occurrences, but the language does not yet have a complete, independently modeled lexical-scope system.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) copies `var_types` for nested blocks.
- [`../../ast_nodes.py`](../../ast_nodes.py) stores `Identifier.resolved_type`.
- [`../../TODO.md`](../../TODO.md) still lists proper scoping.

## Depends on

- [A004 — The language and compiler are experimental](../foundations/A004-project-is-experimental.md)
- [A007 — AST and IR dataclasses are structural contracts](../representations/A007-dataclasses-are-structural-contracts.md)

## Used by

- [A009 — Identifier nodes carry lexical type resolution](../representations/A009-identifiers-carry-lexical-types.md)

## Invalidation signals

- A formal scope tree or symbol table is implemented and `proper scoping` is verified complete.
