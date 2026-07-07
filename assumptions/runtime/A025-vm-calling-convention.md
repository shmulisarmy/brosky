# A025 — VM calls and returns follow one calling convention

- **Status:** Active
- **Confidence:** High

## Assumption

Callers save a stack location, arguments occupy cells from that base, calls create a frame with a return address, and returns replace the frame region with returned cells.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py) emits `SaveStackLocation` before calls.
- [`../../vm.py`](../../vm.py) handles `CallFunction3` and `ReturnValue2`.
- [`../../tests/test_vm.py`](../../tests/test_vm.py) exercises argument passing and return values.

## Depends on

- [A021 — Runtime values occupy explicit stack cells](A021-values-use-stack-cells.md)
- [A024 — Concrete function addresses are unique](A024-function-addresses-are-unique.md)

## Used by

- [A026 — `main.py` is the end-to-end smoke path](A026-main-py-is-end-to-end-smoke-path.md)

## Invalidation signals

- Frames, arguments, or return values move to a different memory model.
