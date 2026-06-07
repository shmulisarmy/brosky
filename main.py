


from brosky_parser import parse_file
from type_compiler import type_check_function, type_check_struct
from generate_ir import create_stmt_ir
from generic_instantiations import collect_generic_instantiations
from ast_nodes import FunctionDecl, StructDecl

program = parse_file    ("main.code")

for name, decl in program.items():
    match decl:
        case FunctionDecl():
            type_check_function(program, decl)
        case StructDecl():
            type_check_struct(program, decl)
        case _:
            raise Exception(f"Unknown declaration type: {decl}")

print("Generic function instantiations:")
for line in collect_generic_instantiations(program).formatted_lines():
    print(line)



for name, decl in program.items():
    match decl:
        case FunctionDecl():
            print(f"\n\n\n\nGenerating IR for function {name}")
            for statement in decl.body.statements:
                create_stmt_ir(program, decl, statement)
        case _:
            pass