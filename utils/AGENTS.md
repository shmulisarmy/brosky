# Purpose

- Provide shared diagnostic formatting and lightweight logging helpers.

# Ownership

- `colors.py` owns ANSI color wrappers.
- `decorators.py` owns logging decorators used during compiler and runtime inspection.

# Local Contracts

- Helpers must not change the wrapped function’s return value or argument semantics.
- Diagnostic formatting is not part of AST, IR, type, or runtime identity.
- Keep imports from `utils/` one-way; utilities must not depend on compiler subsystems.

# Work Guidance

- Avoid adding general compiler behavior to this folder.
- Make logging opt-in or easy to remove when output volume affects tests and debugging.

# Verification

- Run a direct smoke check for changed helpers and the focused tests of their consumers.

# Child DOX Index

- No child DOX files.
