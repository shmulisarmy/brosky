# Purpose

- Define stack-cell sizes and field offsets for primitive, pointer, string, struct, and generic struct values.

# Ownership

- This contract owns `size.py`.
- It covers `size_of` and `field_offset`.

# Local Contracts

- Cell counts must match lowering and VM load/store behavior.
- Field ordering must remain identical in struct literal lowering, offset calculation, and runtime formatting.
- Generic struct layout must use the same concrete specialization produced by the type system.
- Unknown types and missing fields must fail with the exact type or field context needed to diagnose layout.

# Work Guidance

- Treat any size change as a calling-convention and memory-layout migration.
- Check strings, pointers, nested structs, and arrays when adding a new storage representation.

# Verification

- Run IR-generation and VM tests.
- Exercise a concrete nested or generic struct through `size_of` and `field_offset`.

# Child DOX Index

- No child DOX files.
