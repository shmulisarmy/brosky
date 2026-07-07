# A016 — Specialized formal parameters must match actual types

- **Status:** Violated by current implementation
- **Confidence:** Medium

## Assumption

The intended contract appears to be that, after inference, the complete formal parameter type is substituted and must equal the actual argument type, preserving fixed nested information such as the `int` in `$Container<int>`.

## Evidence

- [`../../generic_resolver.py`](../../generic_resolver.py) computes the substituted `expected_type`, but the comparison and error are currently commented out.
- [`../../tests/test_generic_resolver.py`](../../tests/test_generic_resolver.py) expects `$Container<int>` matched against `Array<string>` to fail, and that test currently fails.

## Depends on

- [A012 — Ordinary calls to generic functions are rewritten](A012-ordinary-generic-calls-are-rewritten.md)
- [A015 — Recursive substitution preserves and maps children](A015-substitution-preserves-and-maps-children.md)
- [A037 — Type equality is structural and marker-insensitive](../representations/A037-type-equality-is-structural.md)

## Used by

- [A017 — Every omitted generic argument must be inferred](A017-all-generic-arguments-must-resolve.md)

## Invalidation signals

- The disabled equality check is restored and the focused test passes, raising this assumption back to an active enforced contract.
- The test is intentionally changed because the language adopts coercion, subtyping, or variance that permits non-equal argument types.
