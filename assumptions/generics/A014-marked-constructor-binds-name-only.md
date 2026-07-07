# A014 — A marked constructor binds only its name

- **Status:** Active
- **Confidence:** High

## Assumption

When a marked formal node has children, such as `$Container<T>`, inference binds `Container` to the actual constructor name only and preserves the formal children.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) creates `Type(name=actual.name)` for marked nodes with subtypes.
- Tests infer `Container = Array` separately from `T = int`.

## Depends on

- [A008 — Types are recursive constructor trees](../representations/A008-types-are-recursive-constructor-trees.md)
- [A010 — `$` marks an inference position](A010-dollar-marks-inference-position.md)
- [A011 — Inference paths encode parameter and subtype positions](A011-inference-path-shape.md)

## Used by

- [A015 — Recursive substitution preserves and maps children](A015-substitution-preserves-and-maps-children.md)

## Invalidation signals

- Type constructors become first-class values with richer kinds or constraints.
