# A012 — Ordinary calls to generic functions are rewritten

- **Status:** Active
- **Confidence:** High

## Assumption

During [[post-parse generic-call resolution]](../../concepts/generic-resolution/AGENTS.md), a regular-looking `FunctionCall` whose callee declares type parameters is resolved into a `GenericFunctionCall` with concrete inferred type arguments before type checking and IR generation.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) creates `FunctionCall` for calls without `<...>`.
- [`../../generic_resolver.py`](../../generic_resolver.py) returns `GenericFunctionCall` when the callee is generic.

## Depends on

- [A002 — The compiler is an ordered pass pipeline](../foundations/A002-compiler-is-ordered-pass-pipeline.md)
- [A033 — Generic-call resolution is a separate post-parse step](../foundations/A033-generic-call-resolution-is-post-parse.md)
- [A007 — AST and IR dataclasses are structural contracts](../representations/A007-dataclasses-are-structural-contracts.md)
- [A009 — Identifier nodes carry lexical type resolution](../representations/A009-identifiers-carry-lexical-types.md)
- [A010 — `$` marks an inference position](A010-dollar-marks-inference-position.md)
- [A011 — Inference paths encode parameter and subtype positions](A011-inference-path-shape.md)

## Used by

- [A016 — Specialized formal parameters must match actual types](A016-specialized-formals-match-actuals.md)
- [A017 — Every omitted generic argument must be inferred](A017-all-generic-arguments-must-resolve.md)
- [A018 — Generic instantiation analysis is reachable and finite](A018-instantiation-analysis-is-reachable-and-finite.md)
- [A040 — Explicit generic calls bypass inference](A040-explicit-generic-calls-bypass-inference.md)
- [A041 — Value and type argument arity is exact](A041-generic-arity-is-exact.md)

## Invalidation signals

- Generic calls remain implicit in later passes or acquire a different AST node.
