# A034 — Semicolons and newlines are statement separators

- **Status:** Active
- **Confidence:** High

## Assumption

The tokenizer normalizes both semicolons and physical newlines into `NEWLINE` tokens, so the parser treats them as equivalent statement separators.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) emits `Token("NEWLINE", ...)` for both characters.

## Depends on

- [A001 — Live code is the behavioral source of truth](A001-live-code-is-source-of-truth.md)

## Used by

- None.

## Invalidation signals

- Semicolons gain distinct grammar or newlines become insignificant.
