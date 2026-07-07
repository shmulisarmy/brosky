# Purpose

- Define the ownership boundary for Brosky builtin functions as that subsystem grows.

# Ownership

- This contract owns `builtins.py`.
- The file is currently an empty placeholder. Builtin call recognition lives in `generate_ir.py`, while execution lives in `vm.py`.

# Local Contracts

- Do not claim `builtins.py` is the active implementation until call lowering or runtime behavior is moved into it.
- Builtin names, type arguments, argument stack layout, return layout, and side effects must agree across lowering and VM dispatch.
- Empty source declarations used only as intrinsic signatures are excluded from ordinary function IR generation.
- A future migration into this file must preserve behavior and update the root and affected conceptual contracts.

# Work Guidance

- Centralize declarative builtin metadata here before moving execution logic if duplication begins to drift.
- Keep compiler recognition and runtime implementation changes in the same reviewed change.

# Verification

- Run focused IR-generation and VM tests for every affected builtin.
- Exercise the builtin with concrete type arguments and inspect its stack effect.

# Child DOX Index

- No child DOX files.
