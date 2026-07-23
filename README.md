# Brosky

Brosky is an experimental compiler and virtual machine for a small, statically
typed programming language. The compiler parses `main.code`, resolves and type
checks the program, specializes generic functions, lowers the result through
multiple intermediate-representation stages, and executes the linked
instructions in a stack-based virtual machine.

The language currently demonstrates functions, generics, structs, pointers,
heap-backed arrays, loops, recursive calls, and value-producing `if` blocks.

## Requirements

- Python 3.12 or newer (verified with Python 3.14)

## Setup

From the repository root, create and activate a virtual environment:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Run the compiler and VM

The entry point reads `main.code` from the current working directory:

```sh
python main.py
```

The command prints compiler diagnostics and the generated instruction stream,
then runs the program in the virtual machine. Edit `main.code` to experiment
with the language.

To inspect only the reachable concrete generic-function instantiations, run:

```sh
python generic_instantiations.py main.code
```

## Run the tests

```sh
python -m unittest -v
```

The suite covers the parser, generic-instantiation analysis, IR generation, and
virtual machine. Use `python main.py` as the end-to-end smoke test.

## Project layout

- `main.code` — sample Brosky program
- `brosky_parser.py` and `ast_nodes.py` — tokenizer, parser, and AST model
- `generic_resolver.py` — generic-call resolution and type-argument inference
- `type_compiler.py` — static type checking and type substitution
- `generic_instantiations.py` — reachable generic-instantiation analysis
- `generate_ir.py` and `ir_nodes.py` — IR definitions and lowering
- `size.py` — runtime size and struct-field layout calculations
- `vm.py` — stack-and-heap virtual machine
- `main.py` — compiler pipeline, instruction linking, and execution entry point
- `tests/` — parser, generic-analysis, IR, and VM tests

## Current status

Brosky is a compiler/runtime prototype rather than a production-ready language.
See `TODO.md` for planned language features and known areas of ongoing work.
