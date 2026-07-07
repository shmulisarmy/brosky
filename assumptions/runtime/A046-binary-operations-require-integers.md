# A046 — VM binary operations currently require integers

- **Status:** Active
- **Confidence:** High

## Assumption

All binary instructions reaching the VM currently require both operand types to be `int`, including comparisons.

## Evidence

- [`../../vm.py`](../../vm.py) asserts `left_type == right_type == Type("int")`.
- [`../../generate_ir.py`](../../generate_ir.py) emits the same instruction class for arithmetic and comparisons.

## Depends on

- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)

## Used by

- None.

## Invalidation signals

- Operator dispatch supports strings, booleans, floats, or user-defined types.
