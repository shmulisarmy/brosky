# A022 — Struct field ordering must agree across passes

- **Status:** Active
- **Confidence:** High

## Assumption

Struct literal lowering, field-offset calculation, storage, and runtime formatting must use the same deterministic field order.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py), [`../../size.py`](../../size.py), and [`../../vm.py`](../../vm.py) sort fields by name.

## Depends on

- [A020 — Layout specialization occurs after symbolic IR](A020-layout-specialization-follows-symbolic-ir.md)
- [A021 — Runtime values occupy explicit stack cells](A021-values-use-stack-cells.md)

## Used by

- [A048 — Struct defaults fill omitted literal fields](A048-struct-defaults-fill-omissions.md)

## Invalidation signals

- Struct layout is changed to declaration order or explicit offsets everywhere.
