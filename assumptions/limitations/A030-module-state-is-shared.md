# A030 — Module-level caches and heaps are shared state

- **Status:** Active
- **Confidence:** High

## Assumption

Generic struct expansions and heap storage persist at module scope across operations in one Python process unless explicitly reset.

## Evidence

- [`../../type_compiler.py`](../../type_compiler.py) defines `generic_expanded_structs` globally.
- [`../../vm.py`](../../vm.py) defines `heap` globally.

## Depends on

- [A001 — Live code is the behavioral source of truth](../foundations/A001-live-code-is-source-of-truth.md)
- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)

## Used by

- [A045 — Arrays use a three-cell header and heap payload](../runtime/A045-arrays-use-header-and-heap.md)
- [A050 — Generic struct cache identity is string-derived](A050-generic-cache-key-is-string-derived.md)

## Invalidation signals

- State moves into compiler or VM instances with explicit lifecycle control.
