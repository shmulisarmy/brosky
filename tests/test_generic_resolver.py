import unittest

from ast_nodes import GenericFunctionCall, IntLiteral, Type
from brosky_parser import parse_program
from generate_ir import generate_function_ir
from generic_resolver import GenericInferenceError
from type_compiler import recursively_mapped_type, type_check_program


class GenericResolverTest(unittest.TestCase):
    def test_infers_leaf_type_from_regular_call(self):
        program = parse_program(
            """
            function print<T>(value $T) {}

            function main() {
                print(42)
            }
            """
        )

        self.assertEqual(program["print"].dollar_sign_paths, [[0]])
        self.assertEqual(
            program["main"].body.statements[0],
            GenericFunctionCall(
                name="print",
                arguments=[IntLiteral(value=42)],
                type_arguments=[Type(name="int")],
            ),
        )

    def test_infers_nested_type_and_records_parameter_paths(self):
        program = parse_program(
            """
            struct Array<T> {
                item T
            }

            function display<T>(values Array<$T>, fallback $T) {}

            function main() {
                var values Array<int>
                display(values, 42)
            }
            """
        )

        self.assertEqual(program["display"].dollar_sign_paths, [[0, 0], [1]])
        call = program["main"].body.statements[1]
        self.assertIsInstance(call, GenericFunctionCall)
        self.assertEqual(call.type_arguments, [Type(name="int")])

    def test_infers_constructor_and_nested_type_independently(self):
        program = parse_program(
            """
            struct Array<T> {
                item T
            }

            function use<Container, Item>(value $Container<$Item>) {}

            function main() {
                var values Array<int>
                use(values)
            }
            """
        )

        self.assertEqual(program["use"].dollar_sign_paths, [[0], [0, 0]])
        call = program["main"].body.statements[1]
        self.assertIsInstance(call, GenericFunctionCall)
        self.assertEqual(
            call.type_arguments,
            [Type(name="Array"), Type(name="int")],
        )

    def test_constructor_inference_preserves_fixed_inner_type(self):
        program = parse_program(
            """
            struct Array<T> {
                item T
            }

            function consume<Container>(value $Container<int>) {}

            function main() {
                var values Array<int>
                consume(values)
            }
            """
        )

        call = program["main"].body.statements[1]
        self.assertIsInstance(call, GenericFunctionCall)
        self.assertEqual(call.type_arguments, [Type(name="Array")])

    def test_rejects_constructor_inference_when_inner_type_does_not_match(self):
        with self.assertRaisesRegex(
            GenericInferenceError,
            r"produced Array<int>.*argument has type Array<string>",
        ):
            parse_program(
                """
                struct Array<T> {
                    item T
                }

                function consume<Container>(value $Container<int>) {}

                function main() {
                    var values Array<string>
                    consume(values)
                }
                """
            )

    def test_rejects_conflicting_inference(self):
        with self.assertRaisesRegex(
            GenericInferenceError,
            "Conflicting inference for T",
        ):
            parse_program(
                """
                function same<T>(left $T, right $T) {}

                function main() {
                    same(1, "different")
                }
                """
            )

    def test_requires_marker_or_explicit_type_arguments(self):
        with self.assertRaisesRegex(
            GenericInferenceError,
            r"mark an inference position with \$",
        ):
            parse_program(
                """
                function identity<T>(value T) T {
                    return value
                }

                function main() {
                    identity(1)
                }
                """
            )

    def test_recursive_mapping_replaces_constructor_name_and_maps_children(self):
        result = recursively_mapped_type(
            Type(name="Container", subtypes=[Type(name="Item")]),
            {
                "Container": Type(name="Array"),
                "Item": Type(name="int"),
            },
        )

        self.assertEqual(
            result,
            Type(name="Array", subtypes=[Type(name="int")]),
        )

    def test_infers_from_block_result_declared_inside_branch(self):
        program = parse_program(
            """
            function consume<T>(value $T) {}

            function main() {
                consume(if 1 < 2 {
                    var local int = 1
                    << local
                } else {
                    var local int = 2
                    << local
                })
            }
            """
        )

        call = program["main"].body.statements[0]
        self.assertIsInstance(call, GenericFunctionCall)
        self.assertEqual(call.type_arguments, [Type(name="int")])
        generate_function_ir(program, program["main"])

    def test_same_named_branch_locals_keep_their_lexical_types(self):
        program = parse_program(
            """
            function main() {
                var result int = if 1 < 2 {
                    var local int = 1
                    << local
                } else {
                    var local string = "wrong"
                    << local
                }
            }
            """
        )

        with self.assertRaisesRegex(
            AssertionError,
            "If expression types must match",
        ):
            type_check_program(program)

    def test_loop_local_assignment_uses_resolved_identifier_type(self):
        program = parse_program(
            """
            function main() {
                while 1 < 2 {
                    var local int = 0
                    local = local + 1
                }
            }
            """
        )

        type_check_program(program)

    def test_rejects_marker_on_non_type_parameter(self):
        with self.assertRaisesRegex(
            GenericInferenceError,
            r"\$int.*is not a type parameter",
        ):
            parse_program(
                """
                function bad<T>(value $int) {}
                """
            )

    def test_rejects_marker_outside_parameter_type(self):
        with self.assertRaisesRegex(
            SyntaxError,
            "only allowed in function parameter types",
        ):
            parse_program(
                """
                function bad<T>() $T {}
                """
            )


if __name__ == "__main__":
    unittest.main()
