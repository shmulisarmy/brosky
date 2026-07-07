# A047 — Jumps locate symbolic labels at runtime

- **Status:** Active
- **Confidence:** High

## Assumption

Stage-three jump instructions still carry symbolic labels and directions, and the VM scans forward or backward through instructions to locate the matching label.

## Evidence

- [`../../ir_nodes.py`](../../ir_nodes.py) includes `Jump` and `JumpIfZero` unchanged in `IRInstruction3`.
- [`../../vm.py`](../../vm.py) scans instructions in each jump handler.

## Depends on

- [A019 — IR stages have distinct responsibilities](../representations/A019-ir-stages-are-distinct.md)

## Used by

- None.

## Invalidation signals

- Linking converts labels into direct numeric jump targets.
