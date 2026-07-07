# Purpose

- Lower typed AST declarations, statements, expressions, and lvalues into symbolic stage-one IR.

# Ownership

- This contract owns `generate_ir.py`.
- It covers program/function lowering, statement and expression lowering, label generation, lvalue address generation, calls, builtins, and struct literal layout order.

# Local Contracts

- Preserve source evaluation order unless the language contract explicitly says otherwise.
- Keep address production separate from loading addressed values so assignments, pointers, and field access share one lvalue model.
- Every emitted instruction must belong to the stage-one union and carry enough type information for later layout specialization.
- Labels must be unique within a function and jumps must target labels with the correct direction.
- Builtin recognition must stay synchronized with VM builtin execution and any future `builtins.py` ownership.
- Runtime intrinsics whose declarations exist only for typing must not be emitted as ordinary function bodies.
- Every void function that can fall through, including an empty function, must end with an explicit void return so flattening assigns each function a real instruction address.
- Reject non-void fallthrough before flattening; never represent a function as a zero-length instruction list.

# Work Guidance

- Lower one AST form at a time and assert the exact instruction sequence in focused tests.
- For stack bugs, write down the stack shape before and after each emitted instruction.

# Verification

- Run `./venv/bin/python -m unittest tests.test_generate_ir`.
- Also run relevant VM tests when instruction order or stack effects change.

# Child DOX Index

- No child DOX files.
