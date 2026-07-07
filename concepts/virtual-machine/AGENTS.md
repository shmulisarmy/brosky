# Purpose

- Execute linked instructions using explicit stack frames, addresses, stack cells, heap storage, control flow, and builtin operations.

# Ownership

- This contract owns `vm.py`.
- It covers `StackFrame`, `Address`, `VirtualMachine`, instruction dispatch, call/return behavior, stack helpers, heap-backed arrays, builtins, and runtime formatting.

# Local Contracts

- Every instruction handler must match the current stage-three instruction dataclass and its documented stack effect.
- Addresses are distinct runtime values; reject plain integers where an `Address` is required.
- Calls, saved stack locations, frame bases, return addresses, and returned cell ranges form one calling-convention contract.
- Returning from the outermost frame returns zero cells as `None`, one cell as that value, and multiple cells as a list.
- Load, store, return, and builtin sizes must come from the same layout rules as lowering.
- Keep module-level heap behavior explicit; tests that rely on isolation must reset or avoid shared heap state.

# Work Guidance

- Diagnose runtime failures from the linked instruction stream and stack shape at the failing program counter.
- Add the smallest direct instruction-stream test for a VM invariant before relying on the full compiler pipeline.

# Verification

- Run `./venv/bin/python -m unittest tests.test_vm`.
- For compiler-generated instruction changes, also run the corresponding IR test and inspect the linked stream.

# Child DOX Index

- No child DOX files.
