import unittest

from ir_nodes import (
    BinaryOperation,
    CallFunction3,
    Jump,
    JumpIfZero,
    Label,
    LoadAddressedValue2,
    LoadIntLiteral,
    LoadLocalAddress2,
    ReturnValue2,
    SaveStackLocation,
    StoreAddressedValue2,
    StoreLocal2,
    ExtendStackBy,
)
from ast_nodes import Type
from vm import StackFrame, VirtualMachine


class VirtualMachineTest(unittest.TestCase):
    def test_calls_function_with_arguments_and_returns_value(self):
        instructions = [
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            LoadLocalAddress2(1),
            LoadAddressedValue2(1),
            BinaryOperation("+", Type("int"), Type("int"), Type("int")),
            ReturnValue2(1),
            SaveStackLocation(),
            LoadIntLiteral(2),
            LoadIntLiteral(3),
            CallFunction3(0),
            ReturnValue2(1),
        ]

        vm = VirtualMachine(instructions=instructions, pc=6)
        vm.frames.append(StackFrame(base=0, return_address=None))

        self.assertEqual(vm.run(), 5)

    def test_runs_jumps_and_addressed_stores(self):
        instructions = [
            ExtendStackBy(1),
            LoadIntLiteral(0),
            StoreLocal2(0, 1),
            Label("loop_start"),
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            LoadIntLiteral(3),
            BinaryOperation("<", Type("int"), Type("int"), Type("bool")),
            JumpIfZero(label="loop_end", direction="forward"),
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            LoadIntLiteral(1),
            BinaryOperation("+", Type("int"), Type("int"), Type("int")),
            LoadLocalAddress2(0),
            StoreAddressedValue2(1),
            Jump(label="loop_start", direction="backward"),
            Label("loop_end"),
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            ReturnValue2(1),
        ]

        vm = VirtualMachine(instructions=instructions, pc=0)
        vm.frames.append(StackFrame(base=0, return_address=None))

        self.assertEqual(vm.run(), 3)


if __name__ == "__main__":
    unittest.main()
