# A019 — IR stages have distinct responsibilities

- **Status:** Active
- **Confidence:** High

## Assumption

Stage one is symbolic and typed, stage two resolves layout details, and stage three resolves concrete call targets for VM execution.

## Evidence

- [`../../ir_nodes.py`](../../ir_nodes.py) defines `IRInstruction1`, `IRInstruction2`, and `IRInstruction3`.
- [`../../main.py`](../../main.py) contains explicit stage conversion functions.

## Depends on

- [A002 — The compiler is an ordered pass pipeline](../foundations/A002-compiler-is-ordered-pass-pipeline.md)
- [A007 — AST and IR dataclasses are structural contracts](A007-dataclasses-are-structural-contracts.md)

## Used by

- [A020 — Layout specialization occurs after symbolic IR](../runtime/A020-layout-specialization-follows-symbolic-ir.md)
- [A021 — Runtime values occupy explicit stack cells](../runtime/A021-values-use-stack-cells.md)
- [A023 — Every compiled function has an instruction address](../runtime/A023-functions-have-instruction-addresses.md)
- [A024 — Concrete function addresses are unique](../runtime/A024-function-addresses-are-unique.md)
- [A027 — Runtime intrinsics are signatures, not compiled bodies](../runtime/A027-intrinsics-are-signatures.md)
- [A046 — VM binary operations currently require integers](../runtime/A046-binary-operations-require-integers.md)
- [A047 — Jumps locate symbolic labels at runtime](../runtime/A047-jumps-scan-for-labels.md)

## Invalidation signals

- IR stages are merged or their responsibilities are reassigned.
