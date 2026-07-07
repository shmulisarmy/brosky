# A045 — Arrays use a three-cell header and heap payload

- **Status:** Active
- **Confidence:** High

## Assumption

`Array<T>` is represented by three stack cells for capacity, heap pointer, and length, while elements live in the module-level heap.

## Evidence

- [`../../main.code`](../../main.code) declares the three fields.
- [`../../vm.py`](../../vm.py) creates and mutates this header in `new_array`, `array_add`, and `array_print`.

## Depends on

- [A021 — Runtime values occupy explicit stack cells](A021-values-use-stack-cells.md)
- [A044 — Pointers occupy one address cell](A044-pointers-use-one-address-cell.md)
- [A030 — Module-level caches and heaps are shared state](../limitations/A030-module-state-is-shared.md)

## Used by

- None.

## Invalidation signals

- Arrays become a primitive runtime object with a different header.
