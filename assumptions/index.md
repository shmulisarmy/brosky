# Brosky Assumption Graph

Each file contains one working assumption. `Depends on` points toward premises; `Used by` points toward assumptions that consume that premise. Every dependency edge is recorded in both directions.

## Foundations

- [A001 — Live code is the behavioral source of truth](foundations/A001-live-code-is-source-of-truth.md)
- [A002 — The compiler is an ordered pass pipeline](foundations/A002-compiler-is-ordered-pass-pipeline.md)
- [A003 — `main.code` is the primary integration fixture](foundations/A003-main-code-is-integration-fixture.md)
- [A004 — The language and compiler are experimental](foundations/A004-project-is-experimental.md)
- [A005 — Tests encode intended behavior](foundations/A005-tests-encode-intended-behavior.md)
- [A006 — The repository virtual environment is authoritative](foundations/A006-venv-python-is-authoritative.md)
- [A033 — Generic-call resolution is a separate post-parse step](foundations/A033-generic-call-resolution-is-post-parse.md)
- [A034 — Semicolons and newlines are statement separators](foundations/A034-semicolons-and-newlines-separate-statements.md)
- [A035 — Top-level declaration names are unique](foundations/A035-top-level-names-are-unique.md)
- [A036 — Methods are flattened with synthetic `this`](foundations/A036-methods-flatten-with-this.md)

## Representations

- [A007 — AST and IR dataclasses are structural contracts](representations/A007-dataclasses-are-structural-contracts.md)
- [A008 — Types are recursive constructor trees](representations/A008-types-are-recursive-constructor-trees.md)
- [A009 — Identifier nodes carry lexical type resolution](representations/A009-identifiers-carry-lexical-types.md)
- [A019 — IR stages have distinct responsibilities](representations/A019-ir-stages-are-distinct.md)
- [A037 — Type equality is structural and marker-insensitive](representations/A037-type-equality-is-structural.md)
- [A038 — Block expressions yield through final `<<`](representations/A038-block-values-use-final-pass.md)
- [A039 — Variable declarations carry explicit types](representations/A039-variable-types-are-explicit.md)

## Generic inference

- [A010 — `$` marks an inference position](generics/A010-dollar-marks-inference-position.md)
- [A011 — Inference paths encode parameter and subtype positions](generics/A011-inference-path-shape.md)
- [A012 — Ordinary calls to generic functions are rewritten](generics/A012-ordinary-generic-calls-are-rewritten.md)
- [A013 — A marked leaf binds the complete actual type](generics/A013-marked-leaf-binds-complete-type.md)
- [A014 — A marked constructor binds only its name](generics/A014-marked-constructor-binds-name-only.md)
- [A015 — Recursive substitution preserves and maps children](generics/A015-substitution-preserves-and-maps-children.md)
- [A016 — Specialized formal parameters must match actual types](generics/A016-specialized-formals-match-actuals.md)
- [A017 — Every omitted generic argument must be inferred](generics/A017-all-generic-arguments-must-resolve.md)
- [A018 — Generic instantiation analysis is reachable and finite](generics/A018-instantiation-analysis-is-reachable-and-finite.md)
- [A040 — Explicit generic calls bypass inference](generics/A040-explicit-generic-calls-bypass-inference.md)
- [A041 — Value and type argument arity is exact](generics/A041-generic-arity-is-exact.md)
- [A042 — Non-generic functions are default analysis roots](generics/A042-nongeneric-functions-are-analysis-roots.md)

## Lowering and runtime

- [A020 — Layout specialization occurs after symbolic IR](runtime/A020-layout-specialization-follows-symbolic-ir.md)
- [A021 — Runtime values occupy explicit stack cells](runtime/A021-values-use-stack-cells.md)
- [A022 — Struct field ordering must agree across passes](runtime/A022-field-order-must-agree.md)
- [A023 — Every compiled function has an instruction address](runtime/A023-functions-have-instruction-addresses.md)
- [A024 — Concrete function addresses are unique](runtime/A024-function-addresses-are-unique.md)
- [A025 — VM calls and returns follow one calling convention](runtime/A025-vm-calling-convention.md)
- [A026 — `main.py` is the end-to-end smoke path](runtime/A026-main-py-is-end-to-end-smoke-path.md)
- [A027 — Runtime intrinsics are signatures, not compiled bodies](runtime/A027-intrinsics-are-signatures.md)
- [A029 — Builtin behavior spans multiple modules](runtime/A029-builtins-span-modules.md)
- [A043 — Strings occupy three stack cells](runtime/A043-strings-use-three-cells.md)
- [A044 — Pointers occupy one address cell](runtime/A044-pointers-use-one-address-cell.md)
- [A045 — Arrays use a three-cell header and heap payload](runtime/A045-arrays-use-header-and-heap.md)
- [A046 — VM binary operations currently require integers](runtime/A046-binary-operations-require-integers.md)
- [A047 — Jumps locate symbolic labels at runtime](runtime/A047-jumps-scan-for-labels.md)
- [A048 — Struct defaults fill omitted literal fields](runtime/A048-struct-defaults-fill-omissions.md)
- [A049 — Pointer field access automatically dereferences](runtime/A049-pointer-field-access-auto-dereferences.md)

## Limitations and maintenance

- [A028 — Lexical scope support is incomplete](limitations/A028-lexical-scope-is-incomplete.md)
- [A030 — Module-level caches and heaps are shared state](limitations/A030-module-state-is-shared.md)
- [A031 — `main.code` contains runtime-unreachable examples](limitations/A031-main-code-has-unreachable-examples.md)
- [A032 — Roadmap status is not proof of implementation](limitations/A032-roadmap-status-is-not-proof.md)
- [A050 — Generic struct cache identity is string-derived](limitations/A050-generic-cache-key-is-string-derived.md)
- [A051 — Type failures use assertions and exceptions](limitations/A051-type-errors-use-assertions.md)
- [A052 — Dead code remains in later compiler passes](limitations/A052-dead-code-is-not-eliminated.md)
