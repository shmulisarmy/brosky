# A029 — Builtin behavior spans multiple modules

- **Status:** Active
- **Confidence:** High

## Assumption

Builtin contracts are distributed across source signatures, lowering recognition, layout rules, and VM dispatch; no single file currently owns the whole behavior.

## Evidence

- [`../../main.code`](../../main.code) declares builtin signatures.
- [`../../generate_ir.py`](../../generate_ir.py) recognizes builtin names.
- [`../../vm.py`](../../vm.py) executes builtin operations.
- [`../../builtins.py`](../../builtins.py) is not yet the complete owner.

## Depends on

- [A001 — Live code is the behavioral source of truth](../foundations/A001-live-code-is-source-of-truth.md)
- [A027 — Runtime intrinsics are signatures, not compiled bodies](A027-intrinsics-are-signatures.md)

## Used by

- [A026 — `main.py` is the end-to-end smoke path](A026-main-py-is-end-to-end-smoke-path.md)

## Invalidation signals

- Builtin metadata and implementation are centralized behind one API.
