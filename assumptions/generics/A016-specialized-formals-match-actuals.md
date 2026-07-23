# A016 — Specialized formal parameters must match actual types

- **Status:** Active design constraint
- **Confidence:** High

## Assumption

After inference, the complete formal parameter type is substituted and must equal the actual argument type, preserving fixed nested information such as the `int` in `$Container<int>`.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) substitutes the inferred type map into each formal parameter and raises `GenericInferenceError` when it differs from the actual argument type.
- [`../../tests/test_generic_resolver.py`](../../tests/test_generic_resolver.py) verifies that `$Container<int>` matched against `Array<string>` fails while the matching `Array<int>` call resolves.

## Depends on

- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A015 — Recursive substitution preserves and maps children](A015-substitution-preserves-and-maps-children.md)
- [A037 — Type equality is structural and marker-insensitive](../representations/A037-type-equality-is-structural.md)

## Used by

- [A017 — Every omitted generic argument must be inferred](A017-all-generic-arguments-must-resolve.md)

## Invalidation signals

- The resolver stops comparing fully substituted formal parameter types with actual argument types.
- The test is intentionally changed because the language adopts coercion, subtyping, or variance that permits non-equal argument types.
