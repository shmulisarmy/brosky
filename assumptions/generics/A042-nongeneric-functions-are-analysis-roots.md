# A042 — Non-generic functions are default analysis roots

- **Status:** Active
- **Confidence:** High

## Assumption

Unless entrypoints are supplied explicitly, generic-instantiation analysis starts from every non-generic function, not only `main`.

## Evidence

- [`../../generic_instantiations.py`](../../generic_instantiations.py) constructs `root_names` from all functions without type parameters.

## Depends on

- [A018 — Generic instantiation analysis is reachable and finite](A018-instantiation-analysis-is-reachable-and-finite.md)

## Used by

- None.

## Invalidation signals

- Analysis defaults to one explicit program entrypoint.
