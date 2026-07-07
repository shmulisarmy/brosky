# A021 — Runtime values occupy explicit stack cells

- **Status:** Active
- **Confidence:** High

## Assumption

Each value occupies a known number of contiguous VM stack cells determined by its type.

## Evidence

- [`../../size.py`](../../size.py) returns integer cell counts.
- [`../../vm.py`](../../vm.py) loads, stores, returns, and formats slices by size.

## Depends on

- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)
- [A020 — Layout specialization occurs after symbolic IR](A020-layout-specialization-follows-symbolic-ir.md)

## Used by

- [A022 — Struct field ordering must agree across passes](A022-field-order-must-agree.md)
- [A025 — VM calls and returns follow one calling convention](A025-vm-calling-convention.md)
- [A043 — Strings occupy three stack cells](A043-strings-use-three-cells.md)
- [A044 — Pointers occupy one address cell](A044-pointers-use-one-address-cell.md)
- [A045 — Arrays use a three-cell header and heap payload](A045-arrays-use-header-and-heap.md)

## Invalidation signals

- Values become boxed references, tagged objects, or register values without fixed contiguous layouts.
