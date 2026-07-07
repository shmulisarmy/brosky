# A011 — Inference paths encode parameter and subtype positions

- **Status:** Active
- **Confidence:** High

## Assumption

An inference path has the form `[parameter_index, subtype_index, ...]` and selects corresponding formal and actual type nodes.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) prefixes subtype paths with the parameter index.
- Resolver tests assert paths such as `[0]` and `[0, 0]`.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)
- [A010 — `$` marks an inference position](A010-dollar-marks-inference-position.md)

## Used by

- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A013 — A marked leaf binds the complete actual type](A013-marked-leaf-binds-complete-type.md)
- [A014 — A marked constructor binds only its name](A014-marked-constructor-binds-name-only.md)

## Invalidation signals

- Inference switches to constraint objects or named paths rather than positional traversal.
