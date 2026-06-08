import unittest

from ast_nodes import Type
from brosky_parser import parse_program
from generate_ir import generate_function_ir, generate_program_ir
from ir_nodes import (
    AddOffset,
    BinaryOperation,
    BuildStruct,
    CallFunction,
    DeclareLocalNamed,
    FunctionIR,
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
    ReturnValue,
    SaveStackLocation,
    StoreAddressedValue,
    StoreLocal,
)


class IRGenerationTest(unittest.TestCase):
    def test_generates_instruction_objects_for_return_expression(self):
        program = parse_program(
            """
            function add(a int, b int) int {
                return a + b
            }
            """
        )

        self.assertEqual(
            generate_function_ir(program, program["add"]),
            FunctionIR(
                name="add",
                return_type=Type(name="int"),
                parameters=(
                    IRParameter(name="a", type=Type(name="int")),
                    IRParameter(name="b", type=Type(name="int")),
                ),
                instructions=(
                    LoadLocalAddress(name="a"),
                    LoadAddressedValue(),
                    LoadLocalAddress(name="b"),
                    LoadAddressedValue(),
                    BinaryOperation(
                        operator="+",
                        left_type=Type(name="int"),
                        right_type=Type(name="int"),
                        result_type=Type(name="int"),
                    ),
                    ReturnValue(),
                ),
            ),
        )

    def test_generates_labels_for_control_flow(self):
        program = parse_program(
            """
            function main() {
                var a int = 1
                var b int = 2
                while (a < b) {
                    a = a + 1
                }
                a = if a > b {
                    a
                } else {
                    b
                }
            }
            """
        )

        self.assertEqual(
            generate_function_ir(program, program["main"]).instructions,
            (
                DeclareLocalNamed(name="a", type=Type(name="int")),
                LoadIntLiteral(value=1),
                StoreLocal(name="a"),
                DeclareLocalNamed(name="b", type=Type(name="int")),
                LoadIntLiteral(value=2),
                StoreLocal(name="b"),
                Label(name="while_start_0"),
                LoadLocalAddress(name="a"),
                LoadAddressedValue(),
                LoadLocalAddress(name="b"),
                LoadAddressedValue(),
                BinaryOperation(
                    operator="<",
                    left_type=Type(name="int"),
                    right_type=Type(name="int"),
                    result_type=Type(name="bool"),
                ),
                JumpIfZero(target="while_end_0"),
                LoadLocalAddress(name="a"),
                LoadAddressedValue(),
                LoadIntLiteral(value=1),
                BinaryOperation(
                    operator="+",
                    left_type=Type(name="int"),
                    right_type=Type(name="int"),
                    result_type=Type(name="int"),
                ),
                LoadLocalAddress(name="a"),
                StoreAddressedValue(),
                Jump(target="while_start_0"),
                Label(name="while_end_0"),
                LoadLocalAddress(name="a"),
                LoadAddressedValue(),
                LoadLocalAddress(name="b"),
                LoadAddressedValue(),
                BinaryOperation(
                    operator=">",
                    left_type=Type(name="int"),
                    right_type=Type(name="int"),
                    result_type=Type(name="bool"),
                ),
                JumpIfZero(target="if_else_0"),
                LoadLocalAddress(name="a"),
                LoadAddressedValue(),
                Jump(target="if_end_0"),
                Label(name="if_else_0"),
                LoadLocalAddress(name="b"),
                LoadAddressedValue(),
                Label(name="if_end_0"),
                LoadLocalAddress(name="a"),
                StoreAddressedValue(),
            ),
        )

    def test_generates_struct_field_and_call_instructions(self):
        program = parse_program(
            """
            struct Person {
                name string
                age int
            }

            function add(a int, b int) int {
                return a + b
            }

            function main() {
                var person Person = Person{name: "John", age: 30}
                var name string = person.name
                var total int = add(person.age, 1)
            }
            """
        )

        self.assertEqual(
            generate_program_ir(program),
            IRProgram(
                functions=(
                    FunctionIR(
                        name="add",
                        return_type=Type(name="int"),
                        parameters=(
                            IRParameter(name="a", type=Type(name="int")),
                            IRParameter(name="b", type=Type(name="int")),
                        ),
                        instructions=(
                            LoadLocalAddress(name="a"),
                            LoadAddressedValue(),
                            LoadLocalAddress(name="b"),
                            LoadAddressedValue(),
                            BinaryOperation(
                                operator="+",
                                left_type=Type(name="int"),
                                right_type=Type(name="int"),
                                result_type=Type(name="int"),
                            ),
                            ReturnValue(),
                        ),
                    ),
                    FunctionIR(
                        name="main",
                        return_type=Type(name="void"),
                        parameters=(),
                        instructions=(
                            DeclareLocalNamed(name="person", type=Type(name="Person")),
                            LoadIntLiteral(value=30),
                            LoadStringLiteral(value="John"),
                            BuildStruct(
                                type_name="Person",
                                field_names=("age", "name"),
                            ),
                            StoreLocal(name="person"),
                            DeclareLocalNamed(name="name", type=Type(name="string")),
                            LoadLocalAddress(name="person"),
                            LoadFieldAddress1(struct_name="Person", field_name="name"),
                            AddOffset(),
                            LoadAddressedValue(),
                            StoreLocal(name="name"),
                            DeclareLocalNamed(name="total", type=Type(name="int")),
                            SaveStackLocation(),
                            LoadLocalAddress(name="person"),
                            LoadFieldAddress1(struct_name="Person", field_name="age"),
                            AddOffset(),
                            LoadAddressedValue(),
                            LoadIntLiteral(value=1),
                            CallFunction(name="add"),
                            StoreLocal(name="total"),
                        ),
                    ),
                ),
            ),
        )


if __name__ == "__main__":
    unittest.main()
