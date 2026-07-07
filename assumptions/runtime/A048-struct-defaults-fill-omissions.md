# A048 — Struct defaults fill omitted literal fields

- **Status:** Active
- **Confidence:** High

## Assumption

When a struct literal omits a field, lowering evaluates the declaration’s default value; omission without a default is invalid.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py) lowers defaults for fields absent from a literal.
- [`../../type_compiler.py`](../../type_compiler.py) rejects missing fields without defaults.

## Depends on

- [A022 — Struct field ordering must agree across passes](A022-field-order-must-agree.md)

## Used by

- None.

## Invalidation signals

- Defaults are materialized earlier or field omission semantics change.
