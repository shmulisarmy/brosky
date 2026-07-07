# A040 — Explicit generic calls bypass inference

- **Status:** Active
- **Confidence:** High

## Assumption

Calls written with `<...>` are parsed directly as `GenericFunctionCall` and preserve their explicit type arguments instead of using `$` path inference.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) constructs `GenericFunctionCall` for generic-call syntax.
- [`../../generic_resolver.py`](../../generic_resolver.py) handles non-empty `type_arguments` before inference.

## Depends on

- [A033 — Generic-call resolution is a separate post-parse step](../foundations/A033-generic-call-resolution-is-post-parse.md)
- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)

## Used by

- [A041 — Value and type argument arity is exact](A041-generic-arity-is-exact.md)

## Invalidation signals

- Explicit and inferred arguments can be mixed or explicit arguments are re-inferred.
