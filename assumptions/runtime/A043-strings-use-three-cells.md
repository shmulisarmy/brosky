# A043 — Strings occupy three stack cells

- **Status:** Active
- **Confidence:** High

## Assumption

The current runtime representation of `string` occupies three contiguous cells, with the Python string value in the first cell.

## Evidence

- [`../../size.py`](../../size.py) returns `3` for `string`.
- [`../../vm.py`](../../vm.py) pushes `[value, None, None]` and prints the first cell.

## Depends on

- [A021 — Runtime values occupy explicit stack cells](A021-values-use-stack-cells.md)

## Used by

- None.

## Invalidation signals

- Strings move to one pointer cell or a different header layout.
