# Purpose

- Maintain granular, evidence-backed assumptions about the Brosky codebase as a navigable dependency graph.
- Keep assumptions separate from observed facts and make downstream reasoning auditable.

# Ownership

- `index.md` owns the graph legend and categorized assumption index.
- Every other Markdown file under this folder owns one atomic assumption.

# Local Contracts

- Each assumption file must include: ID, status, confidence, assumption statement, evidence, `Depends on`, `Used by`, and invalidation signals.
- Dependency links must be bidirectional: if A lists B under `Depends on`, B must list A under `Used by`.
- Use standard relative Markdown links. Link text begins with the target assumption ID.
- An empty relationship section must contain `- None.`
- Evidence should cite live source, tests, runtime behavior, or explicit project documentation; evidence is not itself another assumption.
- Keep one claim per file. Split claims when they can change independently.

# Work Guidance

- Add the smallest assumption needed to make reasoning explicit.
- Prefer confidence `High`, `Medium`, or `Low`; reduce confidence when evidence is indirect or the area is actively experimental.
- Update or retire assumptions when source changes invalidate their evidence.
- Do not use an assumption note to redefine runtime behavior; source and tests remain authoritative.

# Verification

- Validate that every assumption is indexed.
- Validate that every local Markdown link resolves.
- Validate reciprocal `Depends on` and `Used by` edges.
- Review changed assumptions whenever their cited source contracts change.

# Child DOX Index

- `app/AGENTS.md` owns the interactive assumption-graph viewer.
