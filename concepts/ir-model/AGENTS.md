# Purpose

- Define the typed intermediate representations used between source analysis and VM execution.

# Ownership

- This contract owns `ir_nodes.py`.
- It covers program/function IR, stage-one symbolic instructions, stage-two layout-aware instructions, stage-three linked instructions, unions, and formatting.

# Local Contracts

- Keep each IR stage explicit and typed; stage-specific data must not leak backward into an earlier stage.
- Update the applicable `IRInstruction1`, `IRInstruction2`, or `IRInstruction3` union whenever an instruction is added or replaced.
- Instruction fields are public contracts consumed by lowering, linking, VM pattern matches, and structural tests.
- Control-flow instructions use symbolic labels and direction until a deliberate linking pass replaces them.
- Formatting functions must match the current dataclass fields and must not define semantics.

# Work Guidance

- Prefer a new instruction or stage transformation over overloaded fields with stage-dependent meaning.
- Search every pattern match and test constructor before changing an instruction signature.

# Verification

- Run `./venv/bin/python -m unittest tests.test_generate_ir tests.test_vm`.
- Run a repository-wide search for every changed instruction class.

# Child DOX Index

- No child DOX files.
