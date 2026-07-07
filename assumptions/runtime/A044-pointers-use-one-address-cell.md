# A044 — Pointers occupy one address cell

- **Status:** Active
- **Confidence:** High

## Assumption

A `Pointer<T>` occupies one stack cell containing an `Address`, independent of the size of `T`.

## Evidence

- [`../../size.py`](../../size.py) returns `1` for `Pointer`.
- [`../../vm.py`](../../vm.py) models addresses with the `Address` dataclass.

## Depends on

- [A021 — Runtime values occupy explicit stack cells](A021-values-use-stack-cells.md)

## Used by

- [A045 — Arrays use a three-cell header and heap payload](A045-arrays-use-header-and-heap.md)
- [A049 — Pointer field access automatically dereferences](A049-pointer-field-access-auto-dereferences.md)

## Invalidation signals

- Pointers gain metadata or become opaque host references.
