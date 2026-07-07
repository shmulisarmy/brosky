# Purpose

- Provide folder-scale DOX ownership for durable concepts that are currently implemented as root-level files.
- Keep source layout unchanged while making concept-specific instructions binding through explicit mappings.

# Ownership

- This registry owns the mapping between root-level project artifacts and the child contracts below.
- A mapped child contract applies to its listed source artifact even though that artifact is not physically inside the child folder.

# Local Contracts

- Before editing a mapped artifact, read the root `AGENTS.md`, this registry, and the mapped child `AGENTS.md`.
- When one change touches multiple mapped artifacts, all of their child contracts apply.
- Concept folders contain documentation only. Do not move source files here unless the user separately requests a code reorganization.
- Keep every mapping exact and refresh it whenever a root-level artifact is added, renamed, removed, or changes conceptual ownership.

# Work Guidance

- Prefer one child contract per durable concept or independently evolving root-level artifact.
- Put cross-cutting repository rules in the root contract; put file-specific invariants and checks in the mapped child.

# Verification

- Confirm every indexed child file exists.
- Confirm every project-owned root file is either mapped here or explicitly owned by the root contract.

# Child DOX Index

- `ast-nodes/AGENTS.md` owns `ast_nodes.py`.
- `parser/AGENTS.md` owns `brosky_parser.py`.
- `generic-resolution/AGENTS.md` owns `generic_resolver.py`.
- `type-system/AGENTS.md` owns `type_compiler.py`.
- `generic-instantiations/AGENTS.md` owns `generic_instantiations.py`.
- `memory-layout/AGENTS.md` owns `size.py`.
- `ir-model/AGENTS.md` owns `ir_nodes.py`.
- `ir-generation/AGENTS.md` owns `generate_ir.py`.
- `virtual-machine/AGENTS.md` owns `vm.py`.
- `pipeline-orchestration/AGENTS.md` owns `main.py`.
- `integration-program/AGENTS.md` owns `main.code`.
- `builtins/AGENTS.md` owns `builtins.py` and documents the current cross-file builtin implementation.
- `roadmap/AGENTS.md` owns `TODO.md`.
- `project-tooling/AGENTS.md` owns `project-rc.sh`.
