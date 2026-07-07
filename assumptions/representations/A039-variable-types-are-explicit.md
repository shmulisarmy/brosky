# A039 — Variable declarations carry explicit types

- **Status:** Active
- **Confidence:** High

## Assumption

Every parsed variable declaration includes a declared type; initializer-based variable type inference is not currently part of the grammar.

## Evidence

- [`../../brosky_parser.py`](../../brosky_parser.py) always calls `_parse_type()` after a variable name.
- [`../../TODO.md`](../../TODO.md) lists type inference for variables as unfinished.

## Depends on

- [A004 — The language and compiler are experimental](../foundations/A004-project-is-experimental.md)

## Used by

- [A009 — Identifier nodes carry lexical type resolution](A009-identifiers-carry-lexical-types.md)

## Invalidation signals

- `var name = value` becomes valid and tested.
