# A010 — `$` marks an inference position

- **Status:** Active
- **Confidence:** High

## Assumption

`$` annotates the exact type node from which an omitted generic type argument may be inferred; it is not part of runtime type identity.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) records `$` as `Type.dollarSign`.
- [`../../generic_resolver.py`](../../generic_resolver.py) collects only marked nodes.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)

## Used by

- [A011 — Inference paths encode parameter and subtype positions](A011-inference-path-shape.md)
- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A013 — A marked leaf binds the complete actual type](A013-marked-leaf-binds-complete-type.md)
- [A014 — A marked constructor binds only its name](A014-marked-constructor-binds-name-only.md)

## Invalidation signals

- `$` gains runtime meaning or inference is allowed from every unmarked parameter automatically.
