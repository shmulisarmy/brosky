# A002 — The compiler is an ordered pass pipeline

- **Status:** Active
- **Confidence:** High

## Assumption

Behavior is introduced by ordered transformations: parsing, [[post-parse generic-call resolution]](../../concepts/generic-resolution/AGENTS.md), type checking, generic-instantiation discovery, symbolic IR, layout-aware IR, linking, then VM execution.

## Evidence

- [`../../main.py`](../../main.py) invokes these stages in sequence.
- [`../../ir_nodes.py`](../../ir_nodes.py) defines three instruction unions.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)

## Used by

- [A012 — Ordinary calls to generic functions are rewritten](../generics/A012-ordinary-generic-calls-are-rewritten.md)
- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)
- [A026 — `main.py` is the end-to-end smoke path](../runtime/A026-main-py-is-end-to-end-smoke-path.md)
- [A027 — Runtime intrinsics are signatures, not compiled bodies](../runtime/A027-intrinsics-are-signatures.md)
- [A033 — Generic-call resolution is a separate post-parse step](A033-generic-call-resolution-is-post-parse.md)
- [A052 — Dead code remains in later compiler passes](../limitations/A052-dead-code-is-not-eliminated.md)

## Invalidation signals

- Passes are fused into one interpreter or reordered.
- `main.py` stops representing the supported compilation path.
