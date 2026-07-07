# Purpose

- Define the shared syntax-tree and source-level type representations used throughout the compiler.

# Ownership

- This contract owns `ast_nodes.py`.
- It covers AST dataclasses, `Type`, declaration nodes, expression and statement unions, and structural equality relied on by tests and passes.

# Local Contracts

- Keep AST nodes explicit dataclasses with fields that expose language structure directly.
- Update `Expression`, `Statement`, and `TopLevelDecl` whenever a new node belongs in those unions.
- Treat `Type.name`, `Type.subtypes`, and `Type.dollarSign` as cross-pass data. Check consumers before changing their shape or empty-value convention.
- `Type.dollarSign` is an inference annotation, not part of runtime type identity; resolved and substituted types must not retain it.
- `Identifier.resolved_type` carries lexical type information from resolution into later passes but is excluded from structural AST equality.
- Avoid embedding parser, type-checker, lowering, or runtime behavior into representation classes.

# Work Guidance

- Trace every AST shape change through parser construction, generic traversal, type analysis, IR lowering, and structural tests.
- Prefer adding a purpose-built node over encoding a new language construct in an unrelated existing node.

# Verification

- Run `./venv/bin/python -m unittest tests.test_parser tests.test_generate_ir`.
- Run the full suite for union or `Type` changes.

# Child DOX Index

- No child DOX files.
