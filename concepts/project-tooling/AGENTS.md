# Purpose

- Provide small repository-local shell helpers for development and verification.

# Ownership

- This contract owns `project-rc.sh`.
- It currently owns the `run_tests` helper and its interpreter selection.

# Local Contracts

- Keep helpers safe to source into an interactive shell.
- Use the repository virtual environment for Python commands unless the project deliberately changes runtimes.
- Helpers must return the underlying command’s exit status and avoid hidden state changes.

# Work Guidance

- Prefer short composable functions over a large task runner until repeated workflows justify one.
- Update verification instructions in affected contracts when helper names or behavior change.

# Verification

- Run `source project-rc.sh && run_tests`.
- Confirm sourcing the file alone produces no output or side effects.

# Child DOX Index

- No child DOX files.
