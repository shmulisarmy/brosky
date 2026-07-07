# Purpose

- Verify parser, generic-instantiation, IR-lowering, and VM contracts with focused `unittest` coverage.

# Ownership

- `test_parser.py` owns source syntax, AST shape, declaration order, and parse errors.
- `test_generic_resolver.py` owns `$`-marked inference paths, structural generic matching, call rewriting, and recursive type substitution.
- `test_generic_instantiations.py` owns fixed-point generic-instance discovery, recursion termination, and depth warnings.
- `test_generate_ir.py` owns typed stage-one IR shape and lowering order.
- `test_vm.py` owns isolated stack-machine, call, control-flow, and memory-operation behavior.
- `test_settings.py` owns shared source fixtures used by more than one test module.

# Local Contracts

- Assert concrete AST and IR dataclasses when representation shape or instruction order is the behavior under test.
- Keep parser and IR fixtures minimal enough that a failure identifies one language contract.
- VM tests should construct the smallest instruction stream that proves the runtime invariant; do not route through unrelated compiler stages unless the test is intentionally integration-level.
- Shared fixtures must represent syntax supported by the live parser. A fixture change that alters meaning requires review of every importing test.
- Tests must not depend on generated `__pycache__` files or execution order.

# Work Guidance

- Put new coverage in the narrowest existing module. Add a new test module only for a durable subsystem boundary.
- For cross-stage bugs, prefer one focused test at the owning stage and add broader integration coverage only when it protects a distinct contract.
- Keep expected instruction fields synchronized with `ir_nodes.py`; do not weaken assertions to accommodate accidental representation drift.

# Verification

- Run this subtree with `./venv/bin/python -m unittest tests`.
- Run a focused module with `./venv/bin/python -m unittest tests.test_<module>`.
- Finish behavior changes with the repository command `source project-rc.sh && run_tests`.

# Child DOX Index

- No child DOX files.
