# A015 — Recursive substitution preserves and maps children

- **Status:** Active
- **Confidence:** High

## Assumption

Replacing a mapped constructor changes its name while recursively mapping its existing children; replacing a mapped leaf may replace the complete node.

## Evidence

- [`../../type_compiler.py`](../../type_compiler.py) distinguishes mapped nodes with and without existing subtypes.
- Resolver tests require `Container<Item>` plus mappings to become `Array<int>`.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)
- [A013 — A marked leaf binds the complete actual type](A013-marked-leaf-binds-complete-type.md)
- [A014 — A marked constructor binds only its name](A014-marked-constructor-binds-name-only.md)

## Used by

- [A016 — Specialized formal parameters must match actual types](A016-specialized-formals-match-actuals.md)
- [A020 — Layout specialization occurs after symbolic IR](../runtime/A020-layout-specialization-follows-symbolic-ir.md)

## Invalidation signals

- Substitution semantics become nominal, variance-aware, or constraint-based.
