# A049 — Pointer field access automatically dereferences

- **Status:** Active
- **Confidence:** High

## Assumption

Accessing a field through `Pointer<Struct>` automatically loads the pointed-to address before adding the field offset.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py) special-cases pointer target types in `load_expr_stack_ptr_ir`.
- [`../../type_compiler.py`](../../type_compiler.py) unwraps `Pointer` before field lookup.

## Depends on

- [A044 — Pointers occupy one address cell](A044-pointers-use-one-address-cell.md)

## Used by

- None.

## Invalidation signals

- The language requires explicit dereference syntax for field access.
