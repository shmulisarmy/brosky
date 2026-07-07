# Purpose

- Determine expression types, validate program typing, substitute generic types, and expand concrete generic structs.

# Ownership

- This contract owns `type_compiler.py`.
- It covers expression typing, variable lookup, generic substitution, expanded-struct caching, and program/type-checking functions.

# Local Contracts

- Keep `get_expression_type` and `type_check_expression` consistent about every expression form.
- Generic substitution must recurse through nested subtypes without mutating shared source types accidentally.
- When a mapped name is used as a constructor with existing subtypes, replace the constructor name and recursively map the existing children; replace the complete node only when it is a leaf.
- Expanded generic structs must use concrete field types and cache keys that distinguish different specializations.
- Scope lookup must match the language’s actual block and parameter scoping rules.
- Prefer lexical type information attached to each resolved `Identifier`; do not search unrelated branches or the entire function by name.
- Type equality behavior originates in `ast_nodes.py`; do not compensate for representation inconsistencies with unrelated special cases.

# Work Guidance

- Separate type discovery from validation when possible so failures identify the broken contract.
- Clear or isolate module-level specialization caches in tests that require independent programs.

# Verification

- Run parser, generic-instantiation, and IR-generation tests for affected expression forms.
- Add focused type-checking coverage when changing validation behavior.

# Child DOX Index

- No child DOX files.
