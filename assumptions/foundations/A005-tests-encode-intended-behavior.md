# A005 — Tests encode intended behavior

- **Status:** Active
- **Confidence:** High

## Assumption

Focused tests are the strongest local evidence for intended contracts, but passing tests do not prove untested integration behavior.

## Evidence

- [`../../tests/test_generic_resolver.py`](../../tests/test_generic_resolver.py) specifies inference edge cases.
- [`../../tests/test_generate_ir.py`](../../tests/test_generate_ir.py) asserts exact instruction sequences.
- [`../../tests/test_vm.py`](../../tests/test_vm.py) asserts direct VM behavior.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)
- [A006 — The repository virtual environment is authoritative](A006-venv-python-is-authoritative.md)

## Used by

- [A026 — `main.py` is the end-to-end smoke path](../runtime/A026-main-py-is-end-to-end-smoke-path.md)
- [A032 — Roadmap status is not proof of implementation](../limitations/A032-roadmap-status-is-not-proof.md)

## Invalidation signals

- Tests are intentionally converted to snapshots of current bugs rather than desired behavior.
