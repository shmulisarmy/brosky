# Purpose

- Tokenize Brosky source and construct the source-level program representation.

# Ownership

- This contract owns `brosky_parser.py`.
- It covers tokens, precedence, recursive-descent parsing, parse errors, struct methods, implicit `this`, block-value syntax, calls, literals, and type syntax.

# Local Contracts

- Preserve source order in returned declarations and block statements.
- Keep parse errors tied to the current token’s line and column.
- Keep parser output aligned exactly with `ast_nodes.py`; do not hide downstream lowering in parser-only transformations.
- Generic-call inference belongs to the resolver. Verify the live parse API integration point before assuming resolution occurs automatically.
- `$` before a type name marks that exact type node as an inference position; it is legal only in function parameter types, and nested markers must remain attached to their own AST node.
- `<<` is the explicit source marker for passing a value from a block expression.

# Work Guidance

- Add focused syntax examples that distinguish ambiguous forms such as generic calls, comparisons, struct literals, and field access.
- Remove temporary token/debug prints before treating parser output as stable.

# Verification

- Run `./venv/bin/python -m unittest tests.test_parser`.
- For syntax consumed by lowering, also run its focused IR tests.

# Child DOX Index

- No child DOX files.
