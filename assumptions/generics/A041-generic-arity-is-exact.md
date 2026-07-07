# A041 — Value and type argument arity is exact

- **Status:** Active
- **Confidence:** High

## Assumption

Function calls must supply exactly the declared number of value arguments, and explicit generic calls must supply exactly the declared number of type arguments.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) checks both lengths and raises `GenericInferenceError`.

## Depends on

- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A040 — Explicit generic calls bypass inference](A040-explicit-generic-calls-bypass-inference.md)

## Used by

- None.

## Invalidation signals

- Default, variadic, or partially explicit arguments are implemented.
