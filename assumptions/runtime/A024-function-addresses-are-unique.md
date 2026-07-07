# A024 — Concrete function addresses are unique

- **Status:** Active
- **Confidence:** High

## Assumption

Each concrete function name plus type-argument tuple maps to one unique start address in the flattened instruction stream.

## Evidence

- [`../../main.py`](../../main.py) keys specialized functions by formatted generic name and rejects duplicates.
- Flattening records start addresses before appending each non-empty instruction list.

## Depends on

- [A035 — Top-level declaration names are unique](../foundations/A035-top-level-names-are-unique.md)
- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)
- [A023 — Every compiled function has an instruction address](A023-functions-have-instruction-addresses.md)

## Used by

- [A025 — VM calls and returns follow one calling convention](A025-vm-calling-convention.md)

## Invalidation signals

- Calls use symbol objects or relocations rather than integer instruction addresses.
