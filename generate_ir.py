from __future__ import annotations

from collections import defaultdict
from math import exp
from turtle import st

from ast_nodes import (
    Assignment,
    BinaryExpr,
    Block,
    Expression,
    FieldAccess,
    FunctionCall,
    FunctionDecl,
    GenericFunctionCall,
    Identifier,
    IfExpr,
    IntLiteral,
    PassValueFromBlock,
    ReturnStmt,
    Statement,
    StringLiteral,
    StructDecl,
    StructLiteral,
    Type,
    VarDecl,
    WhileStmt,
)

from ir_nodes import (
    AddOffset,
    BinaryOperation,
    CallBuiltinFunction,
    CallFunction,
    CallGenericFunction,
    DeclareLocalNamed,
    FunctionIR,
    IRInstruction1,
    IRParameter,
    IRProgram,
    Jump,
    JumpIfZero,
    Label,
    LoadAddressedValue,
    LoadFieldAddress1,
    LoadIntLiteral,
    LoadLocalAddress,
    LoadStringLiteral,
    ReturnValue1,
    SaveStackLocation,
    StoreAddressedValue,
    StoreLocal,
)
from type_compiler import get_expression_type, get_or_make_generic_expanded_struct, recursively_mapped_type

BUILTIN_FUNCTIONS = ["print", "array_add", "new_array", "array_print"]
INTRINSIC_FUNCTIONS = set(BUILTIN_FUNCTIONS) | {"pointer_of", "deref"}
_SUPPORTED_BINARY_OPERATORS = {"+", "-", "*", "/", "<", ">", "<=", ">=", "==", "!="}


class _LabelFactory:
    def __init__(self):
        self._counts: dict[str, int] = defaultdict(int)

    def make(self, prefix: str) -> str:
        count = self._counts[prefix]
        self._counts[prefix] += 1
        return f"{prefix}_{count}"


def generate_program_ir(program: dict[str, StructDecl | FunctionDecl]) -> IRProgram:
    functions = [
        generate_function_ir(program, decl)
        for decl in program.values()
        if (
            isinstance(decl, FunctionDecl)
            and decl.name not in INTRINSIC_FUNCTIONS
        )
    ]
    return IRProgram(functions=tuple(functions))


def generate_function_ir(
    program: dict[str, StructDecl | FunctionDecl],
    function: FunctionDecl,
) -> FunctionIR:
    instructions = create_block_ir(program, function, function.body)
    can_fall_through = (
        not instructions
        or not isinstance(instructions[-1], ReturnValue1)
    )
    if can_fall_through:
        if function.return_type != Type(name="void"):
            raise ValueError(
                f"Non-void function {function.name} can fall through without "
                f"returning a value"
            )
        instructions.append(ReturnValue1(type=Type(name="void")))
    return FunctionIR(
        name=function.name,
        return_type=function.return_type,
        parameters=tuple(
            IRParameter(name=parameter.name, type=parameter.type)
            for parameter in function.parameters
        ),
        instructions=tuple(instructions),
    )


def create_stmt_ir(
    program: dict[str, StructDecl | FunctionDecl],
    function: FunctionDecl,
    statement: Statement,
    labels: _LabelFactory | None = None,
) -> list[IRInstruction1]:
    labels = labels or _LabelFactory()

    match statement:
        case ReturnStmt():
            instructions = []
            if statement.value is not None:
                instructions.extend(
                create_expression_ir(program, function, statement.value, labels)
                )
            instructions.append(ReturnValue1(get_expression_type(program, function, statement.value)))
            return instructions

        case VarDecl():
            instructions: list[IRInstruction1] = [
                DeclareLocalNamed(name=statement.name, type=statement.type)
            ]
            if statement.value is not None:
                instructions.extend(
                    create_expression_ir(program, function, statement.value, labels)
                )
                instructions.append(StoreLocal(name=statement.name))
            return instructions

        case Assignment():
            instructions = create_expression_ir(program, function, statement.value, labels)
            instructions.extend(load_expr_stack_ptr_ir(program, function, statement.target))
            instructions.append(StoreAddressedValue(type=get_expression_type(program, function, statement.value)))
            return instructions

        case WhileStmt():
            start_label = labels.make("while_start")
            end_label = labels.make("while_end")
            instructions = [Label(start_label)]
            instructions.extend(
                create_expression_ir(program, function, statement.condition, labels)
            )
            instructions.append(JumpIfZero(label=end_label, direction="forward"))
            instructions.extend(create_block_ir(program, function, statement.body, labels))
            instructions.append(Jump(label=start_label, direction="backward"))
            instructions.append(Label(end_label))
            return instructions

        case IfExpr() | FunctionCall() | GenericFunctionCall():
            return create_expression_ir(program, function, statement, labels)
        case PassValueFromBlock():
            return create_expression_ir(program, function, statement.value, labels)
        case _:
            raise Exception(f"Unknown statement type: {statement}")


def create_block_ir(
    program: dict[str, StructDecl | FunctionDecl],
    function: FunctionDecl,
    block: Block,
    labels: _LabelFactory | None = None,
) -> list[IRInstruction1]:
    labels = labels or _LabelFactory()
    instructions: list[IRInstruction1] = []
    for statement in block.statements:
        instructions.extend(create_stmt_ir(program, function, statement, labels))
    return instructions


def create_expression_ir(
    program: dict[str, StructDecl | FunctionDecl],
    function: FunctionDecl,
    expression: Expression,
    labels: _LabelFactory | None = None,
) -> list[IRInstruction1]:
    labels = labels or _LabelFactory()

    match expression:
        case IntLiteral():
            return [LoadIntLiteral(value=expression.value)]

        case StringLiteral():
            return [LoadStringLiteral(value=expression.value)]

        case Identifier():
            instructions = load_expr_stack_ptr_ir(program, function, expression)
            instructions.append(LoadAddressedValue(type=get_expression_type(program, function, expression)))
            return instructions

        case BinaryExpr():
            assert expression.op in _SUPPORTED_BINARY_OPERATORS, (
                f"Unsupported binary operator: {expression.op}"
            )
            left_type = get_expression_type(program, function, expression.left)
            right_type = get_expression_type(program, function, expression.right)
            result_type = get_expression_type(program, function, expression)
            instructions = create_expression_ir(program, function, expression.left, labels)
            instructions.extend(
                create_expression_ir(program, function, expression.right, labels)
            )
            instructions.append(
                BinaryOperation(
                    operator=expression.op,
                    left_type=left_type,
                    right_type=right_type,
                    result_type=result_type,
                )
            )
            return instructions

        case FunctionCall():

            instructions: list[IRInstruction1] = [SaveStackLocation()]
            for arg in expression.arguments:
                instructions.extend(
                    create_expression_ir(program, function, arg, labels)
                )
            if expression.name in BUILTIN_FUNCTIONS:
                instructions.append(CallBuiltinFunction(name=expression.name, type_arguments=tuple(expression.type_arguments)))
            else:
                instructions.append(CallFunction(name=expression.name))
            return instructions

        case GenericFunctionCall():
            instructions: list[IRInstruction1] = [SaveStackLocation()]
            for arg in expression.arguments:
                instructions.extend(
                    create_expression_ir(program, function, arg, labels)
                )
            if expression.name in BUILTIN_FUNCTIONS:
                instructions.append(CallBuiltinFunction(name=expression.name, type_arguments=tuple(expression.type_arguments)))
            elif expression.name == "pointer_of":
                assert isinstance(instructions[-1], LoadAddressedValue)
                instructions.pop()
            elif expression.name == "deref":
                instructions.append(LoadAddressedValue(type=expression.type_arguments[0]))
            else:
                instructions.append(
                    CallGenericFunction(
                        name=expression.name,
                        type_arguments=tuple(expression.type_arguments),
                    )
                )
            return instructions

        case StructLiteral():
            fields = {field.name: field.value for field in expression.fields}
            instructions: list[IRInstruction1] = []
            cls = get_or_make_generic_expanded_struct(program, expression.type)
            for field in sorted(cls.fields, key=lambda field: field.name):
                if field.name not in fields:
                    assert field.value is not None
                    instructions.extend(create_expression_ir(program, function, field.value, labels))
                else:
                    instructions.extend(create_expression_ir(program, function, fields[field.name], labels))
            return instructions

        case FieldAccess():
            instructions = load_expr_stack_ptr_ir(program, function, expression)
            instructions.append(LoadAddressedValue(type=get_expression_type(program, function, expression)))
            return instructions

        case IfExpr():
            else_label = labels.make("if_else")
            end_label = labels.make("if_end")
            instructions = create_expression_ir(
                program, function, expression.condition, labels
            )
            instructions.append(JumpIfZero(label=else_label, direction="forward"))
            instructions.extend(
                create_block_ir(program, function, expression.then_branch, labels)
            )
            instructions.append(Jump(label=end_label, direction="forward"))
            instructions.append(Label(else_label))
            if expression.else_branch is not None:
                instructions.extend(
                    create_block_ir(
                        program, function, expression.else_branch, labels
                    )
                )
            instructions.append(Label(end_label))
            return instructions

        case _:
            raise Exception(f"Unknown expression type: {expression}")


def load_expr_stack_ptr_ir(
    program: dict[str, StructDecl | FunctionDecl],
    function: FunctionDecl,
    expression: Expression,
) -> list[IRInstruction1]:
    match expression:
        case Identifier():
            return [LoadLocalAddress(name=expression.name)]

        case FieldAccess():
            target_type = get_expression_type(program, function, expression.target)
            if target_type.name == "Pointer":
                instructions = load_expr_stack_ptr_ir(program, function, expression.target)
                instructions.append(LoadAddressedValue(type=target_type))
                internal_type = target_type.subtypes[0]
                print(f"{internal_type=}")
                instructions.append(
                    LoadFieldAddress1(
                        struct_type=internal_type,
                        field_name=expression.field,
                    ))
                instructions.append(AddOffset())
            else:
                instructions = load_expr_stack_ptr_ir(program, function, expression.target)
                instructions.append(
                    LoadFieldAddress1(
                        struct_type=target_type,
                        field_name=expression.field,
                    )
                )
                instructions.append(AddOffset())
            return instructions

        case _:
            raise Exception(f"Cannot take offset of expression type: {expression}")
