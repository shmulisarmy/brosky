from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from ir_nodes import (
    AddOffset,
    BinaryOperation,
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
    StoreLocal2,
)


@dataclass(frozen=True)
class Address:
    frame_base: int
    offset: int

    @property
    def absolute(self) -> int:
        return self.frame_base + self.offset


@dataclass
class Frame:
    base: int
    return_address: int | None
    end_address: int


class VirtualMachine:
    def __init__(
        self,
        instructions: Iterable[IRInstruction3],
        function_start_instruction_addresses: dict[str, int],
        function_address_to_name: dict[int, str],
    ):
        self.instructions = list(instructions)
        self.function_start_instruction_addresses = dict(function_start_instruction_addresses)
        self.function_address_to_name = function_address_to_name
        self.function_end_instruction_addresses = self._find_function_ends()
        self.stack: list[object | None] = []
        self.frames: list[Frame] = []
        self.saved_stack_locations: list[int] = []
        self.pc = 0

    def run_function(self, name: str = "main<>", max_steps: int = 10_000_000_000) -> object | None:
        if name not in self.function_start_instruction_addresses:
            raise KeyError(f"Function {name} was not found")

        start = self.function_start_instruction_addresses[name]
        self.pc = start
        self.frames = [
            Frame(
                base=0,
                return_address=None,
                end_address=self.function_end_instruction_addresses[start],
            )
        ]
        self.stack = []
        self.saved_stack_locations = []

        steps = 0
        while self.frames:
            if steps >= max_steps:
                raise RuntimeError(f"VM stopped after {max_steps} steps")
            steps += 1

            frame = self.frames[-1]
            if self.pc >= frame.end_address:
                self._return_without_value()
                continue

            instruction = self.instructions[self.pc]
            self._execute(instruction)

        return self.stack[-1] if self.stack else None

    @property
    def current_frame(self) -> Frame:
        if not self.frames:
            raise RuntimeError("No active frame")
        return self.frames[-1]

    def _execute(self, instruction: IRInstruction3) -> None:
        match instruction:
            case ExtendStackBy(amount=amount):
                self.stack.extend([None] * amount)
                self.pc += 1
            case LoadIntLiteral(value=value):
                self.stack.append(value)
                self.pc += 1
            case LoadStringLiteral(value=value):
                self.stack.extend([value, None, None])
                self.pc += 1
            case LoadLocalAddress2(offset=offset):
                self.stack.append(Address(self.current_frame.base, offset))
                self.pc += 1
            case LoadFieldAddress2(field_offset=field_offset):
                self.stack.append(field_offset)
                self.pc += 1
            case AddOffset():
                offset = self._pop_int()
                address = self._pop_address()
                self.stack.append(Address(address.frame_base, address.offset + offset))
                self.pc += 1
            case LoadAddressedValue2(size=size):
                address = self._pop_address()
                self.stack.extend(self._read(address, size))
                self.pc += 1
            case StoreLocal2(local_offset=local_offset, size=size):
                values = self._pop_cells(size)
                self._write(Address(self.current_frame.base, local_offset), values)
                self.pc += 1
            case StoreAddressedValue():
                address = self._pop_address()
                value = self.stack.pop()
                self._write(address, [value])
                self.pc += 1
            case BinaryOperation(
                operator=operator,
            ):
                right = self._pop_int()
                left = self._pop_int()
                self.stack.append(self._binary_operation(operator, left, right))
                self.pc += 1
            case SaveStackLocation():
                self.saved_stack_locations.append(len(self.stack))
                self.pc += 1
            case CallFunction3(function_start_instruction_location=location):
                if not self.saved_stack_locations:
                    raise RuntimeError("CallFunction3 executed without SaveStackLocation")
                frame_base = self.saved_stack_locations.pop()
                self.frames.append(
                    Frame(
                        base=frame_base,
                        return_address=self.pc + 1,
                        end_address=self.function_end_instruction_addresses[location],
                    )
                )
                self.pc = location
            case ReturnValue2(size=size):
                result = self._pop_cells(size)
                frame = self.frames.pop()
                del self.stack[frame.base :]
                self.stack.extend(result)
                if frame.return_address is None:
                    self.pc = len(self.instructions)
                    self.frames.clear()
                else:
                    self.pc = frame.return_address
            case JumpIfZero(jump_by=jump_by):
                value = self._pop_int()
                self.pc = self.pc + jump_by if value == 0 else self.pc + 1
            case Jump(jump_by=jump_by):
                self.pc += jump_by
            case Label():
                self.pc += 1
            case _:
                raise RuntimeError(f"Unknown instruction: {instruction}")

    def _return_without_value(self) -> None:
        frame = self.frames.pop()
        del self.stack[frame.base :]
        if frame.return_address is None:
            self.pc = len(self.instructions)
            self.frames.clear()
        else:
            self.pc = frame.return_address

    def _read(self, address: Address, size: int) -> list[object | None]:
        end = address.absolute + size
        self._ensure_stack_size(end)
        return list(self.stack[address.absolute : end])

    def _write(self, address: Address, values: list[object | None]) -> None:
        end = address.absolute + len(values)
        self._ensure_stack_size(end)
        self.stack[address.absolute : end] = values

    def _ensure_stack_size(self, size: int) -> None:
        if len(self.stack) < size:
            self.stack.extend([None] * (size - len(self.stack)))

    def _pop_cells(self, size: int) -> list[object | None]:
        if size < 0:
            raise ValueError("Cannot pop a negative number of cells")
        if len(self.stack) < size:
            raise RuntimeError(f"Stack underflow while popping {size} cells")
        values = self.stack[-size:] if size else []
        del self.stack[len(self.stack) - size :]
        return values

    def _pop_int(self) -> int:
        value = self.stack.pop()
        if not isinstance(value, int):
            self.show_error(f"Expected int on stack, got {value!r}")
        return value

    def _pop_address(self) -> Address:
        value = self.stack.pop()
        if not isinstance(value, Address):
            self.show_error(f"Expected address on stack, got {value!r}")
        return value


    def show_error(self, error: str) -> None:
        self.show_stack()
        raise RuntimeError(f"Error: {error}")

    def show_stack(self) -> None:
        print("Stack:")
        current_frame_index = len(self.frames) - 1
        for i in range(len(self.stack)-1, -1, -1):
            value = self.stack[i]
            if self.frames[current_frame_index].base == i:
                print(f"function {self.function_address_to_name[i]}")
                current_frame_index -= 1
            print(f"\t{value}")
        print()

    def _binary_operation(self, operator: str, left: int, right: int) -> int:
        match operator:
            case "+":
                return left + right
            case "-":
                return left - right
            case "*":
                return left * right
            case "/":
                return left // right
            case "<":
                return int(left < right)
            case ">":
                return int(left > right)
            case "<=":
                return int(left <= right)
            case ">=":
                return int(left >= right)
            case "==":
                return int(left == right)
            case "!=":
                return int(left != right)
            case _:
                self.show_error(f"Unsupported binary operator: {operator}")

    def _find_function_ends(self) -> dict[int, int]:
        starts = sorted(self.function_start_instruction_addresses.values())
        ends: dict[int, int] = {}
        for index, start in enumerate(starts):
            if index + 1 < len(starts):
                ends[start] = starts[index + 1]
            else:
                ends[start] = len(self.instructions)
        return ends

