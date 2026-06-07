from type_compiler import get_expression_type
from ast_nodes import *
from typeguard import typechecked

@typechecked
def create_stmt_ir(program, function: FunctionDecl, expression: Statement) -> None:
    match expression:
        case ReturnStmt():
            create_expression_ir(program, function, expression.value)
        case VarDecl():
            create_expression_ir(program, function, expression.value)
            print(f"\tstore stack value into local variable {expression.name}")
        case Assignment():
            create_expression_ir(program, function, expression.value)
            load_offset_ir(program, function, expression.target)
            print(f"\tstore value in stack location on stack")
        case ReturnStmt():
            create_expression_ir(program, function, expression.value)
        case WhileStmt():
            create_expression_ir(program, function, expression.condition)
            print(f"\tjmp if zero to end of while loop")
            create_block_ir(program, function, expression.body)
            print(f"\tjmp to start of while loop")
        case IfExpr():
            create_expression_ir(program, function, expression)
        case FunctionCall():
            create_expression_ir(program, function, expression)
        case GenericFunctionCall():
            create_expression_ir(program, function, expression)
        case _:
            raise Exception(f"Unknown statement type: {expression}")


@typechecked
def create_block_ir(program, function: FunctionDecl, block: Block) -> None:
    for statement in block.statements:
        create_stmt_ir(program, function, statement)
@typechecked
def create_expression_ir(program, function: FunctionDecl, expression: Expression) -> None:
    match expression:
        case IntLiteral():
            print(f"\tLoading integer literal: {expression.value}")
        case StringLiteral():
            print(f"\tLoading string literal: {expression.value}")
        case Identifier():
            load_offset_ir(program, function, expression)
            print(f"\tplace value at offset on the stack")
            
        case BinaryExpr(left, operator, right):
            create_expression_ir(program, function, left)
            create_expression_ir(program, function, right)
            assert operator in ["+", "-", "*", "/", "<", ">"], f"Unsupported binary operator: {operator}"
            assert get_expression_type(program, function, left).name == "int", f"Binary operation {operator} requires int operands and left operand is {get_expression_type(program, function, left).name}"
            assert get_expression_type(program, function, right).name == "int", f"Binary operation {operator} requires int operands and right operand is {get_expression_type(program, function, right).name}"
            print(f"\tPerforming binary int operation: {operator}")
        case FunctionCall():
            print(f"\tsave stack location")
            for arg in expression.arguments:
                create_expression_ir(program, function, arg)
            print(f"\tcalling function {expression.name}")
        case GenericFunctionCall():
            print(f"\tsave stack location")
            for arg in expression.arguments:
                create_expression_ir(program, function, arg)
            print(f"\tcalling function {expression.name}<{','.join(str(t) for t in expression.type_arguments)}>")
        case StructLiteral():
            for field in sorted(expression.fields, key=lambda f: f.name):
                create_expression_ir(program, function, field.value)

        case FieldAccess():
            load_offset_ir(program, function, expression.target)
            print(f"\tplace value at offset on the stack")
            # TODO: add offset calculation for field
        case IfExpr():
            create_expression_ir(program, function, expression.condition)
            print(f"\tjmp if zero to else branch")
            create_expression_ir(program, function, expression.then_branch)
            if expression.else_branch:
                print(f"\tjmp to end of else branch")
                create_expression_ir(program, function, expression.else_branch)

        case _:
            raise Exception(f"Unknown expression type: {expression}")



def load_offset_ir(program, function: FunctionDecl, expression: Expression):
    match expression:
        case Identifier():
            print(f"\tplace identifier {expression.name} offset on stack")
        case FieldAccess():
            type_ = get_expression_type(program, function, expression.target)
            load_offset_ir(program, function, expression.target)
            print(f"\tplace offset for field {expression.field} of cls {type_.name} on stack")
            print(f"\tadd")