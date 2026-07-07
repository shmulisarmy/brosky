# A023 — Every compiled function has an instruction address

- **Status:** Active
- **Confidence:** High

## Assumption

Every ordinary compiled function emits at least one instruction; void fallthrough emits an explicit return and non-void fallthrough is rejected.

## Evidence

- [`../../generate_ir.py`](../../generate_ir.py) appends a void return or rejects non-void fallthrough.
- Tests cover empty void and empty non-void functions.

## Depends on

- [A018 — Generic instantiation analysis is reachable and finite](../generics/A018-instantiation-analysis-is-reachable-and-finite.md)
- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)
- [A027 — Runtime intrinsics are signatures, not compiled bodies](A027-intrinsics-are-signatures.md)

## Used by

- [A024 — Concrete function addresses are unique](A024-function-addresses-are-unique.md)

## Invalidation signals

- The linker gains explicit zero-length symbols with separate address identity.
