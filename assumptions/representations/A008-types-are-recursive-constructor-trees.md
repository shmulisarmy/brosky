# A008 — Types are recursive constructor trees

- **Status:** Active
- **Confidence:** High

## Assumption

A type consists of a constructor name and zero or more recursively nested subtype nodes; generic inference and substitution operate structurally on this tree.

## Evidence

- [`../../ast_nodes.py`](../../ast_nodes.py) defines `Type.name` and `Type.subtypes`.
- [`../../type_compiler.py`](../../type_compiler.py) recursively maps nested subtypes.

## Depends on

- [A007 — AST and IR dataclasses are structural contracts](A007-dataclasses-are-structural-contracts.md)

## Used by

- [A010 — `$` marks an inference position](../generics/A010-dollar-marks-inference-position.md)
- [A011 — Inference paths encode parameter and subtype positions](../generics/A011-inference-path-shape.md)
- [A013 — A marked leaf binds the complete actual type](../generics/A013-marked-leaf-binds-complete-type.md)
- [A014 — A marked constructor binds only its name](../generics/A014-marked-constructor-binds-name-only.md)
- [A015 — Recursive substitution preserves and maps children](../generics/A015-substitution-preserves-and-maps-children.md)
- [A020 — Layout specialization occurs after symbolic IR](../runtime/A020-layout-specialization-follows-symbolic-ir.md)
- [A030 — Module-level caches and heaps are shared state](../limitations/A030-module-state-is-shared.md)
- [A037 — Type equality is structural and marker-insensitive](A037-type-equality-is-structural.md)
- [A050 — Generic struct cache identity is string-derived](../limitations/A050-generic-cache-key-is-string-derived.md)

## Invalidation signals

- Types gain non-tree relationships, constraints, aliases, or identity semantics that cannot be represented by `name + subtypes`.
