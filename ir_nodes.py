from __future__ import annotations

from cProfile import label
from dataclasses import dataclass
from typing import Literal, TypeAlias

from ast_nodes import Type
import size


@dataclass(frozen=True)
class IRParameter:
    name: str
    type: Type


@dataclass(frozen=True)
class IRProgram:
    functions: tuple["FunctionIR", ...]


@dataclass(frozen=True)
class FunctionIR:
    name: str
    return_type: Type
    parameters: tuple[IRParameter, ...]
    instructions: tuple["IRInstruction1", ...]


@dataclass(frozen=True)
class DeclareLocalNamed:
    name: str
    type: Type


@dataclass(frozen=True)
class LoadIntLiteral:
    value: int


@dataclass(frozen=True)
class LoadStringLiteral:
    value: str


@dataclass(frozen=True)
class LoadLocalAddress:
    name: str


@dataclass(frozen=True)
class LoadFieldAddress1:
    struct_type: Type
    field_name: str


@dataclass(frozen=True)
class LoadAddressedValue:
    type: Type


@dataclass(frozen=True)
class AddOffset:
    pass


@dataclass(frozen=True)
class StoreLocal:
    name: str


@dataclass(frozen=True)
class StoreAddressedValue:
    type: Type


@dataclass(frozen=True, order=True)
class CallBuiltinFunction:
    name: str
    type_arguments: tuple[Type, ...]

@dataclass(frozen=True)
class BinaryOperation:
    operator: str
    left_type: Type
    right_type: Type
    result_type: Type
    def __str__(self):
        return f"{self.left_type} {self.operator} {self.right_type} -> {self.result_type}"


@dataclass(frozen=True)
class SaveStackLocation:
    pass


@dataclass(frozen=True)
class CallFunction:
    name: str


@dataclass(frozen=True)
class CallGenericFunction:
    name: str
    type_arguments: tuple[Type, ...]



@dataclass(frozen=True)
class Label:
    name: str


Direction = Literal["forward", "backward"]


@dataclass(frozen=True)
class JumpIfZero:
    label: Label
    direction: Direction




@dataclass(frozen=True)
class Jump:
    label: Label
    direction: Direction


@dataclass(frozen=True)
class ReturnValue1:
    type: Type


IRInstruction1: TypeAlias = (
    DeclareLocalNamed
    | LoadIntLiteral
    | LoadStringLiteral
    | LoadLocalAddress
    | LoadFieldAddress1
    | LoadAddressedValue
    | AddOffset
    | StoreLocal
    | StoreAddressedValue
    | BinaryOperation
    | SaveStackLocation
    | CallFunction
    | CallGenericFunction
    | Label
    | JumpIfZero
    | Jump
    | ReturnValue1
)


def format_ir_program(program: IRProgram) -> list[str]:
    lines: list[str] = []
    for function in program.functions:
        if lines:
            lines.extend(["", "", "", ""])
        lines.extend(format_function_ir(function))
    return lines


def format_function_ir(function: FunctionIR) -> list[str]:
    lines = [f"Generating IR for function {function.name}"]
    lines.extend(format_instruction(instruction) for instruction in function.instructions)
    return lines


def format_instruction(instruction: IRInstruction1) -> str:
    match instruction:
        case DeclareLocalNamed(name=name, type=type_):
            return f"\tdeclare local {name}: {type_}"
        case LoadIntLiteral(value=value):
            return f"\tload integer literal {value}"
        case LoadStringLiteral(value=value):
            return f"\tload string literal {value}"
        case LoadLocalAddress(name=name):
            return f"\tplace identifier {name} offset on stack"
        case LoadFieldAddress1(struct_type=struct_type, field_name=field_name):
            return f"\tplace offset for field {field_name} of cls {struct_type.name} on stack"
        case LoadAddressedValue():
            return "\tplace value at offset on the stack"
        case AddOffset():
            return "\tadd"
        case StoreLocal(name=name):
            return f"\tstore stack value into local variable {name}"
        case StoreAddressedValue():
            return "\tstore value in stack location on stack"
        case BinaryOperation(
            operator=operator,
            left_type=left_type,
            right_type=right_type,
            result_type=result_type,
        ):
            return (
                f"\tperform binary operation {operator}: "
                f"{left_type}, {right_type} -> {result_type}"
            )
        case SaveStackLocation():
            return "\tsave stack location"
        case CallFunction(name=name):
            return f"\tcalling function {name}"
        case CallGenericFunction(name=name, type_arguments=type_arguments):
            type_args = ", ".join(str(type_) for type_ in type_arguments)
            return f"\tcalling function {name}<{type_args}>"
        
        case Label(name=name):
            return f"{name}:"
        case JumpIfZero(label=label, direction=direction):
            return f"\tjmp {direction} to {label} if zero"
        case Jump(label=label, direction=direction):
            return f"\tjmp {direction} to {label}"
        case ReturnValue1(type=type_):
            return f"\treturn value of type {type_}"
        case _:
            raise Exception(f"Unknown IR instruction: {instruction}")



@dataclass(frozen=True)
class LoadLocalAddress2:
    offset: int


@dataclass(frozen=True)
class StoreLocal2:
    local_offset: int
    size: int

@dataclass(frozen=True)
class LoadFieldAddress2:
    field_offset: int


@dataclass(frozen=True)
class LoadAddressedValue2:
    size: int

@dataclass(frozen=True)
class ReturnValue2:
    size: int


@dataclass(frozen=True)
class StoreAddressedValue2:
    size: int
IRInstruction2: TypeAlias = (
    LoadIntLiteral
    | LoadStringLiteral
    | LoadLocalAddress2
    | LoadFieldAddress2
    | LoadAddressedValue2
    | AddOffset
    | StoreLocal2
    | BinaryOperation
    | SaveStackLocation
    | Label
    | JumpIfZero
    | Jump
    | CallFunction
    | CallGenericFunction
    | ReturnValue2
    | StoreAddressedValue2
)




@dataclass(frozen=True)
class CallFunction3:
    function_start_instruction_location: int

@dataclass(frozen=True)
class ExtendStackBy:
    amount: int

IRInstruction3: TypeAlias = (
    LoadIntLiteral
    | LoadStringLiteral
    | LoadLocalAddress2
    | LoadFieldAddress2
    | LoadAddressedValue2
    | AddOffset
    | StoreLocal2
    | StoreAddressedValue2
    | BinaryOperation
    | SaveStackLocation
    | Label
    | JumpIfZero
    | Jump
    | CallFunction3
    | ReturnValue2
    | ExtendStackBy
)
