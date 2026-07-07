# A017 — Every omitted generic argument must be inferred

- **Status:** Active
- **Confidence:** High

## Assumption

A regular-looking call to a generic function is valid only when all declared type parameters receive consistent inferred bindings.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) rejects unresolved and conflicting bindings.
- Tests require an explicit call when no `$` inference position exists.

## Depends on

- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A016 — Specialized formal parameters must match actual types](A016-specialized-formals-match-actuals.md)

## Used by

- [A018 — Generic instantiation analysis is reachable and finite](A018-instantiation-analysis-is-reachable-and-finite.md)

## Invalidation signals

- Partial inference, default type arguments, or unresolved polymorphic calls are introduced.
