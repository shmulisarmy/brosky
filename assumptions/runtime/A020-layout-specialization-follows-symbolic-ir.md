# A020 — Layout specialization occurs after symbolic IR

- **Status:** Active
- **Confidence:** High

## Assumption

Symbolic IR retains source types and names; concrete cell sizes, local offsets, field offsets, and specialized generic types are resolved afterward.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py) emits named locals and typed loads/stores.
- [`../../main.py`](../../main.py) converts those instructions using `size_of` and `field_offset`.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)
- [A015 — Recursive substitution preserves and maps children](../generics/A015-substitution-preserves-and-maps-children.md)
- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)

## Used by

- [A021 — Runtime values occupy explicit stack cells](A021-values-use-stack-cells.md)
- [A022 — Struct field ordering must agree across passes](A022-field-order-must-agree.md)

## Invalidation signals

- Layout becomes known during parsing or symbolic IR generation.
