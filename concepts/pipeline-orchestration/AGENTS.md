# Purpose

- Orchestrate parsing, analysis, generic specialization, IR staging, linking, display, and experimental execution.

# Ownership

- This contract owns `main.py`.
- It covers import-time pipeline setup, stage-one-to-stage-two specialization, instruction flattening, linking, and runtime handoff.

# Local Contracts

- Read the complete live control flow before changing the end-to-end entrypoint or its pass order.
- Keep pass boundaries explicit and preserve the distinction between symbolic, layout-aware, and linked instructions.
- Function names plus concrete type arguments must map uniquely to linked instruction addresses.
- Orchestration may coordinate subsystem APIs but must not quietly redefine their core semantics.

# Work Guidance

- Prefer extracting a reusable pass into its owning module once its contract stabilizes.
- Keep temporary diagnostics out of the stable pass flow and verify what code is reachable before debugging downstream stages.

# Verification

- Run `./venv/bin/python main.py` only after inspecting its current exit and side-effect behavior.
- Run focused subsystem tests plus the full suite for pass-boundary changes.

# Child DOX Index

- No child DOX files.
