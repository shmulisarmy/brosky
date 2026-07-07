# A013 — A marked leaf binds the complete actual type

- **Status:** Active
- **Confidence:** High

## Assumption

When a marked formal node has no children, such as `$T`, it binds to the complete corresponding actual type, including that actual type’s subtypes.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) copies the complete actual node for marked leaves.
- Tests infer `T = Array<int>` when a leaf marker matches that type.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)
- [A010 — `$` marks an inference position](A010-dollar-marks-inference-position.md)
- [A011 — Inference paths encode parameter and subtype positions](A011-inference-path-shape.md)

## Used by

- [A015 — Recursive substitution preserves and maps children](A015-substitution-preserves-and-maps-children.md)

## Invalidation signals

- Leaf inference is restricted to constructor names or decomposed into separate constraints.
