# A018 — Generic instantiation analysis is reachable and finite

- **Status:** Active
- **Confidence:** High

## Assumption

Generic instance discovery walks reachable concrete calls to a fixed point, deduplicates repeated instances, and uses a depth limit for expanding recursive types.

## Evidence

- [`../../generic_instantiations.py`](../../generic_instantiations.py) uses a worklist, processed set, and `max_type_depth`.
- [`../../tests/test_generic_instantiations.py`](../../tests/test_generic_instantiations.py) covers recursion and growth warnings.

## Depends on

- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A017 — Every omitted generic argument must be inferred](A017-all-generic-arguments-must-resolve.md)

## Used by

- [A023 — Every compiled function has an instruction address](../runtime/A023-functions-have-instruction-addresses.md)
- [A042 — Non-generic functions are default analysis roots](A042-nongeneric-functions-are-analysis-roots.md)

## Invalidation signals

- Compilation becomes demand-driven without a precomputed instance set.
