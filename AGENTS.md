# Purpose

- Keep Brosky understandable and runnable as an experimental compiler and virtual machine for the language demonstrated in `main.code`.

# Ownership

- Root Python modules own parsing, type analysis, IR lowering, memory layout, and VM execution.
- `main.code` owns the end-to-end sample program.
- `tests/` owns parser, generic-analysis, IR, and VM checks.
- `README.md` owns user-facing setup and run instructions.
- `requirements.txt` owns third-party Python runtime dependencies.

# Local Contracts

- Run entry-point commands from the repository root because `main.py` reads `main.code` by relative path.
- Keep `requirements.txt` minimal and limited to imported third-party packages.
- Keep Python bytecode, virtual environments, editor settings, and OS metadata out of version control.
- Update `README.md` when setup, entry points, supported Python versions, or primary commands change.
- Preserve the staged compiler boundary: source and AST, type analysis, generic instantiation, IR lowering and linking, then VM execution.
- Require `<< expression` when a block passes a value to an enclosing expression.
- Start VM execution with an explicit root `StackFrame`; `VirtualMachine.run()` returns that frame's value.

# Work Guidance

- Treat the language and runtime as experimental; distinguish demonstrated behavior from planned behavior in `TODO.md`.
- Preserve user changes in `main.code` and generated local artifacts unless a task explicitly includes them.

# Verification

- Run `python main.py` from an activated environment as the end-to-end smoke test.
- Run `python -m unittest -v` for the automated suite and report existing failures accurately.

# Child DOX Index

- No child `AGENTS.md` files are currently required; the root contract governs the repository.
