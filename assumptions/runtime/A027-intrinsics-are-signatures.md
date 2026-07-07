# A027 — Runtime intrinsics are signatures, not compiled bodies

- **Status:** Active
- **Confidence:** High

## Assumption

Functions such as `print`, `new_array`, `array_add`, `array_print`, `pointer_of`, and `deref` use source declarations for typing but are excluded from ordinary function IR generation.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py) defines `INTRINSIC_FUNCTIONS` and filters them from program IR.
- Builtin and pointer operations receive special lowering or VM handling.

## Depends on

- [A002 — The compiler is an ordered pass pipeline](../foundations/A002-compiler-is-ordered-pass-pipeline.md)
- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)

## Used by

- [A023 — Every compiled function has an instruction address](A023-functions-have-instruction-addresses.md)
- [A029 — Builtin behavior spans multiple modules](A029-builtins-span-modules.md)

## Invalidation signals

- Intrinsics are represented separately from source functions or gain actual compiled bodies.
