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
    StoreAddressedValue,
    StoreLocal2,
    ExtendStackBy,
)
from vm import VirtualMachine


class VirtualMachineTest(unittest.TestCase):
    def test_calls_function_with_arguments_and_returns_value(self):
        instructions = [
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            LoadLocalAddress2(1),
            LoadAddressedValue2(1),
            BinaryOperation("+", None, None, None),
            ReturnValue2(1),
            SaveStackLocation(),
            LoadIntLiteral(2),
            LoadIntLiteral(3),
            CallFunction3(0),
            ReturnValue2(1),
        ]

        vm = VirtualMachine(
            instructions,
            {"add<>": 0, "main<>": 6},
            {0: "add<>", 6: "main<>"},
        )

        self.assertEqual(vm.run_function("main<>"), 5)

    def test_runs_jumps_and_addressed_stores(self):
        instructions = [
            ExtendStackBy(1),
            LoadIntLiteral(0),
            StoreLocal2(0, 1),
            Label("loop_start"),
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            LoadIntLiteral(3),
            BinaryOperation("<", None, None, None),
            JumpIfZero(8),
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            LoadIntLiteral(1),
            BinaryOperation("+", None, None, None),
            LoadLocalAddress2(0),
            StoreAddressedValue(),
            Jump(-11),
            LoadLocalAddress2(0),
            LoadAddressedValue2(1),
            ReturnValue2(1),
        ]

        vm = VirtualMachine(instructions, {"main<>": 0}, {0: "main<>"})

        self.assertEqual(vm.run_function("main<>"), 3)


if __name__ == "__main__":
    unittest.main()
