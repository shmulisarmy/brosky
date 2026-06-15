from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Iterable

from ast_nodes import FunctionDecl, StringLiteral, StructDecl, Type
from ir_nodes import (
    AddOffset,
    BinaryOperation,
    CallBuiltinFunction,
    CallFunction3,
    ExtendStackBy,
    IRInstruction3,
    Jump,
    JumpIfZero,
    Label,
    LoadAddressedValue2,
    LoadFieldAddress2,
    LoadIntLiteral,
    LoadLocalAddress2,
    LoadStringLiteral,
    ReturnValue2,
    SaveStackLocation,
    StoreAddressedValue,
    StoreAddressedValue2,
    StoreLocal2,
)
from size import size_of
from type_compiler import get_or_make_generic_expanded_struct, recursively_mapped_type
from utils.colors import green
from utils.decorators import log_with_out_first_arg






@dataclass
class StackFrame:
    base: int
    return_address: int | None



@dataclass
class Address:
    i : int
@dataclass
class VirtualMachine:
    instructions: Iterable[IRInstruction3]
    pc: int
    stack: list[object | None]= field(default_factory=list)
    frames: list[StackFrame] = field(default_factory=list)
    saved_stack_locations: list[int] = field(default_factory=list)

    def stack_read(self, address: Address, size: int) -> list[object | None]:
        return self.stack[address.i : address.i + size]

    def run(self, patch_program: dict[str, FunctionDecl | StructDecl] | None = None) -> object | None:
        while self.frames:
            assert self.pc < len(self.instructions)
            instruction = self.instructions[self.pc]
            should_log = False
            if should_log:
                print(f"{self.stack=}")
                print(f"{instruction=}")
            self.pc += 1


            match instruction:
                case ExtendStackBy(amount=amount):
                    self.stack.extend([None] * amount)
                case LoadIntLiteral(value=value):
                    self.stack.append(value)
                case LoadStringLiteral(value=value):
                    self.stack.extend([value, None, None])
                case LoadLocalAddress2(offset=offset):
                    self.stack.append(Address(self.frames[-1].base + offset))
                case LoadFieldAddress2(field_offset=field_offset):
                    self.stack.append(field_offset)
                case AddOffset():
                    offset = self.stack.pop()
                    address = self.stack.pop()
                    assert isinstance(address, Address)
                    assert isinstance(offset, int)
                    self.stack.append(Address(address.i + offset))
                case LoadAddressedValue2(size=size):
                    address = self.stack.pop()
                    assert isinstance(address, Address)
                    self.stack.extend(self.stack_read(address, size))
                case StoreAddressedValue2(size=size):
                    address = self.stack.pop()
                    assert isinstance(address, Address)
                    value = self.pop_off_the_stack(size)
                    self.stack[address.i : address.i + size] = value
                case SaveStackLocation():
                    self.saved_stack_locations.append(len(self.stack))
                case CallFunction3(function_start_instruction_location=location):
                    if not self.saved_stack_locations:
                        raise RuntimeError("CallFunction3 executed without SaveStackLocation")
                    self.frames.append(
                        StackFrame(
                            base=self.saved_stack_locations.pop(),
                            return_address=self.pc,
                        )
                    )
                    self.pc = location
                case CallBuiltinFunction(name=name, type_arguments=type_arguments):
                    # print(f"calling builtin function {name} with {type_arguments}")
                    match name:
                        case "print":
                                match type_arguments:
                                    case [Type(name="int")]:
                                        print(self.pop_off_the_stack(1)[0])
                                        continue
                                    case [Type(name="string")]:
                                        print(self.pop_off_the_stack(3)[0])
                                        continue
                                    case _:
                                        print(self.to_str(patch_program, type_arguments[0], self.pop_off_the_stack(size_of(patch_program, type_arguments[0]))))
                                        continue
                        case _:
                            raise NotImplementedError()
                    raise NotImplementedError()
                case ReturnValue2(size=size):
                    old_frame = self.frames.pop()
                    return_value = self.pop_off_the_stack(size)
                    if old_frame.return_address is None:
                        raise RuntimeError("ReturnValue2 executed without CallFunction3")
                    self.pc = old_frame.return_address
                    self.stack[old_frame.base : old_frame.base + size] = return_value
                    while old_frame.base + size < len(self.stack):
                        self.stack.pop()
                case BinaryOperation(operator=operator, left_type=left_type, right_type=right_type, result_type=result_type):
                    assert left_type == right_type == Type("int"), f"Binary operation types must match: got {left_type} and {right_type}"
                    right = self.pop_off_the_stack(1)[0]
                    left = self.pop_off_the_stack(1)[0]
                    match operator:
                        case "+":
                            self.stack.append(left + right)
                        case "-":
                            self.stack.append(left - right)
                        case "*":
                            self.stack.append(left * right)
                        case "/":
                            self.stack.append(left / right)
                        case "<":
                            self.stack.append(left < right)
                        case ">":
                            self.stack.append(left > right)
                        case "<=":
                            self.stack.append(left <= right)
                        case ">=":
                            self.stack.append(left >= right)
                        case "==":
                            self.stack.append(left == right)
                        case "!=":
                            self.stack.append(left != right)
                        case _:
                            raise NotImplementedError(f"Unknown binary operator: {operator}")
                case Label(): 
                    pass
                case Jump(label=label, direction=direction):
                    if direction == "forward":
                        while self.pc < len(self.instructions):
                            self.pc += 1
                            if isinstance(self.instructions[self.pc], Label) and self.instructions[self.pc].name == label:
                                break
                            if self.pc == len(self.instructions):
                                raise RuntimeError(f"JumpIfZero label {label} not found")
                    else:
                        while self.pc > 0:
                            self.pc -= 1
                            if isinstance(self.instructions[self.pc], Label) and self.instructions[self.pc].name == label:
                                break
                            if self.pc == 0:
                                    raise RuntimeError(f"JumpIfZero label {label} not found")
                case JumpIfZero(label=label, direction=direction):
                    if self.pop_off_the_stack(1)[0] == 0:
                        if direction == "forward":
                            while self.pc < len(self.instructions):
                                self.pc += 1
                                if isinstance(self.instructions[self.pc], Label) and self.instructions[self.pc].name == label:
                                    break
                                if self.pc == len(self.instructions):
                                    raise RuntimeError(f"JumpIfZero label {label} not found")
                        else:
                            while self.pc > 0:
                                self.pc -= 1
                                if isinstance(self.instructions[self.pc], Label) and self.instructions[self.pc].name == label:
                                    break
                                if self.pc == 0:
                                    raise RuntimeError(f"JumpIfZero label {label} not found")
                case _:
                    raise Exception(f"Unknown instruction: {instruction}")


    def pop_off_the_stack(self, size: int) -> list[object | None]:
        if size < 0:
            raise ValueError("Cannot pop a negative number of cells")
        if len(self.stack) < size:
            raise RuntimeError(f"Stack underflow while popping {size} cells")
        values = self.stack[-size:] if size else []
        del self.stack[len(self.stack) - size :]
        return values



    def to_str(self, program, type_argument: Type, raw_memory: list[object | None], depth: int = 1) -> str:
        match type_argument:
            case Type(name="int"):
                return str(raw_memory[0])
            case Type(name="string"):
                return raw_memory[0]
            case _:
                cls = get_or_make_generic_expanded_struct(program, type_argument)
                string = green(type_argument.name) + "{"
                if len(cls.fields) < 2:
                    string += ", ".join(f"{field.name}: {self.to_str(program, field.type, raw_memory[0:size_of(program, field.type)], depth + 1)}{'}'}" for field in cls.fields)
                    return string
                else:
                    string += "\n"
                for i, field in enumerate(sorted(cls.fields, key=lambda field: field.name)): 
                    size = size_of(program, field.type)
                    string += f"{"    " * depth}{field.name}: {self.to_str(program, field.type, raw_memory[0:size], depth + 1)}"
                    if i < len(cls.fields) - 1:
                        string += ",\n"
                    raw_memory = raw_memory[size:]
                string += f"\n{(depth-1) * '    '}{'}'}"
                return string