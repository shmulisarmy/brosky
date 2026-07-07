# Purpose

- Discover concrete generic function instances reachable from executable entrypoints.

# Ownership

- This contract owns `generic_instantiations.py`.
- It covers `FrozenType`, function instances, call edges, reports, fixed-point traversal, substitution, recursion termination, and depth warnings.

# Local Contracts

- Analysis operates on concrete `FunctionInstance` values and must terminate when an instance is rediscovered.
- Keep report data structured; formatting is a presentation layer over `instantiations`, `edges`, and `warnings`.
- Traverse every expression and statement position that can contain a call.
- Preserve deterministic formatting and sorting even when internal sets are used.
- The depth guard must warn rather than silently discard an expanding specialization chain.

# Work Guidance

- Add traversal support whenever the AST gains a call-containing node.
- Keep reachability rules explicit, especially the distinction between regular and generic calls.

# Verification

- Run `./venv/bin/python -m unittest tests.test_generic_instantiations`.
- Run the analyzer directly on `main.code` when changing report or entrypoint behavior.

# Child DOX Index

- No child DOX files.
