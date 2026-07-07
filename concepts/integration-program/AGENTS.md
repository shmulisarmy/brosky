# Purpose

- Serve as the primary handwritten integration program and evolving example of Brosky language syntax.

# Ownership

- This contract owns `main.code`.
- It covers representative structs, methods, generics, control flow, block values, pointers, arrays, builtins, and entrypoint examples.

# Local Contracts

- Keep examples parseable by the live parser unless the file is deliberately being used to develop new syntax.
- Do not treat successful parsing as proof that type checking, lowering, linking, and VM execution all support the same construct.
- Preserve small examples that exercise important cross-stage behaviors, but avoid using this file in place of focused tests.
- Changes to builtin declarations or generic signatures must remain synchronized with compiler and VM expectations.
- Keep representative `$T`, nested `Array<$T>`, and constructor `$Container<int>` definitions when they protect distinct inference behavior.

# Work Guidance

- When reproducing a bug, minimize the relevant example before changing compiler behavior.
- Mark intentionally unfinished examples clearly if they prevent end-to-end execution.

# Verification

- Parse with `./venv/bin/python -c 'from brosky_parser import parse_file; parse_file("main.code")'`.
- Run only the later stages that are currently reachable and relevant to the change.

# Child DOX Index

- No child DOX files.
