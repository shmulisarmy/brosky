# A050 — Generic struct cache identity is string-derived

- **Status:** Active
- **Confidence:** High

## Assumption

Expanded generic structs are cached under a key constructed from the type name and Python string representation of subtype objects.

## Evidence

- [`../../type_compiler.py`](../../type_compiler.py) uses `f"{type_.name}<{type_.subtypes}>"`.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)
- [A030 — Module-level caches and heaps are shared state](A030-module-state-is-shared.md)

## Used by

- None.

## Invalidation signals

- Cache keys use immutable structural types or cache state becomes per compilation.
