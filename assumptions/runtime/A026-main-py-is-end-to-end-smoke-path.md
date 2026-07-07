# A026 — `main.py` is the end-to-end smoke path

- **Status:** Active
- **Confidence:** High

## Assumption

Running `./venv/bin/python main.py` is the strongest current integration check because it parses `main.code`, type-checks, specializes, links, and executes the VM.

## Evidence

- [`../../main.py`](../../main.py) performs the complete pipeline and starts `VirtualMachine`.

## Depends on

- [A002 — The compiler is an ordered pass pipeline](../foundations/A002-compiler-is-ordered-pass-pipeline.md)
- [A003 — `main.code` is the primary integration fixture](../foundations/A003-main-code-is-integration-fixture.md)
- [A005 — Tests encode intended behavior](../foundations/A005-tests-encode-intended-behavior.md)
- [A006 — The repository virtual environment is authoritative](../foundations/A006-venv-python-is-authoritative.md)
- [A025 — VM calls and returns follow one calling convention](A025-vm-calling-convention.md)
- [A029 — Builtin behavior spans multiple modules](A029-builtins-span-modules.md)
- [A031 — `main.code` contains runtime-unreachable examples](../limitations/A031-main-code-has-unreachable-examples.md)

## Used by

- None.

## Invalidation signals

- A dedicated CLI or integration test replaces `main.py`.
