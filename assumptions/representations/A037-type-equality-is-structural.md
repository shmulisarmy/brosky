# A037 — Type equality is structural and marker-insensitive

- **Status:** Active
- **Confidence:** High

## Assumption

Two `Type` values compare by constructor name and recursive subtype structure; `$` markers do not participate, and `None` versus an empty subtype list both mean no children.

## Evidence

- [`../../ast_nodes.py`](../../ast_nodes.py) implements `Type.__eq__` using name and subtype count/content only.

## Depends on

- [A008 — Types are recursive constructor trees](A008-types-are-recursive-constructor-trees.md)

## Used by

- [A016 — Specialized formal parameters must match actual types](../generics/A016-specialized-formals-match-actuals.md)

## Invalidation signals

- Type equality becomes nominal, marker-sensitive, or constraint-aware.
