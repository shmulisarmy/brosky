# Purpose

- Resolve generic calls and infer type arguments from arguments and expected expression context.
- Document post-parse generic-call resolution as a compiler step distinct from syntax parsing.

# Concept

- Parsing records how a call was written. Ordinary syntax such as `print(value)` produces `FunctionCall`; explicit syntax such as `print<int>(value)` produces `GenericFunctionCall`.
- After the complete program has been parsed, `_GenericResolver` performs semantic callee lookup. If an ordinary `FunctionCall` refers to a function with type parameters, the resolver infers the omitted type arguments and replaces that node with `GenericFunctionCall`.
- `Parser.parse_program` currently invokes the resolver before returning its program. This is API wiring between two sequential steps, not ownership of generic inference by the parser.

# Ownership

- This contract owns `generic_resolver.py`.
- It covers `_GenericResolver`, `$`-marked parameter paths, local variable-type tracking, structural inference, substitution, and conversion from regular to generic call nodes.

# Local Contracts

- Ordinary generic calls infer only through `$`-marked parameter type nodes; unmarked generic calls require explicit type arguments.
- `$` markers are valid only when their name is one of the enclosing function’s declared type parameters.
- Paths use `[parameter index, subtype index, ...]` and must select corresponding nodes from both the formal parameter type and actual argument type.
- A marked leaf such as `$T` binds the complete actual type. A marked constructor with children such as `$Container<T>` binds only the actual constructor name, preserving the formal children for recursive mapping and validation.
- Preserve declared type-parameter order in produced `type_arguments`.
- Do not silently overwrite conflicting inferred bindings; define conflict behavior deliberately.
- After inference, substitute the complete formal parameter and require it to equal the actual argument type so fixed and nested type information remains enforced.
- Nested scopes must not leak local variable bindings into their parent scopes.
- Block-result inference must include declarations made earlier in that block when typing its final `<<` value.
- Verify how the resolver is invoked before changing parser, type-checker, or entrypoint assumptions.

# Work Guidance

- Diagnose surprising specializations at the earliest point where the call node changes.
- Add cases for leaf inference, nested inference, constructor inference, fixed nested types, conflicts, arity mismatches, and unresolved parameters when extending inference.

# Verification

- Run parser and generic-instantiation tests that exercise the affected call shapes.
- Inspect the resolved AST directly for inference changes.

# Child DOX Index

- No child DOX files.
