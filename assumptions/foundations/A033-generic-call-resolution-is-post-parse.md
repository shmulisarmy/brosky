# A033 — Generic-call resolution is a separate post-parse step

- **Status:** Active design constraint
- **Confidence:** High

## Assumption

Parsing and [[post-parse generic-call resolution]](../../concepts/generic-resolution/AGENTS.md) are distinct compiler steps. Parsing determines the syntactic call shape: a call without `<...>` becomes `FunctionCall`, while a call with explicit type arguments becomes `GenericFunctionCall`. After parsing, `_GenericResolver` walks those calls and rewrites an ordinary `FunctionCall` into `GenericFunctionCall` only when its resolved callee is generic, inferring the omitted type arguments at that point.

`Parser.parse_program` currently invokes `_GenericResolver` before returning. That invocation location couples the two steps in the public API, but it does not make generic resolution part of parsing.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) constructs `FunctionCall` for ordinary call syntax and `GenericFunctionCall` for explicit `<...>` syntax.
- [`../../generic_resolver.py`](../../generic_resolver.py) owns `_GenericResolver` and performs the semantic callee lookup, type-argument inference, and `FunctionCall`-to-`GenericFunctionCall` rewrite.
- [`../../brosky_parser.py`](../../brosky_parser.py) currently calls `_GenericResolver(program).resolve()` only after it has parsed all top-level declarations.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)
- [A002 — The compiler is an ordered pass pipeline](A002-compiler-is-ordered-pass-pipeline.md)

## Used by

- [A012 — Ordinary calls to generic functions are rewritten](../generics/A012-ordinary-generic-calls-are-rewritten.md)
- [A040 — Explicit generic calls bypass inference](../generics/A040-explicit-generic-calls-bypass-inference.md)

## Invalidation signals

- The parser itself begins performing semantic callee lookup or type inference while consuming tokens.
- Generic calls stop being normalized in a distinct AST traversal.
