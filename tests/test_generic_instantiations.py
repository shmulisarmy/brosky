import unittest

from brosky_parser import parse_program
from generic_instantiations import FrozenType, collect_generic_instantiations
from tests.test_settings import TEST_PROGRAM


class GenericInstantiationTest(unittest.TestCase):
    def test_collects_recursive_instantiations_from_test_program(self):
        program = parse_program(TEST_PROGRAM)

        report = collect_generic_instantiations(program)

        self.assertEqual(
            report.instantiations,
            {
                "generic_add": {
                    (FrozenType("Person"),),
                    (FrozenType("int"),),
                    (FrozenType("string"),),
                },
                "generic_multiply": {(FrozenType("int"),)},
                "generic_print": {(FrozenType("int"),)},
            },
        )
        self.assertEqual(report.warnings, [])

    def test_stops_on_same_recursive_instantiation(self):
        program = parse_program(
            """
            function again<T>(value T) T {
                again<T>(value)
                return value
            }

            function main() {
                var result int = again<int>(1)
            }
            """
        )

        report = collect_generic_instantiations(program)

        self.assertEqual(
            report.instantiations,
            {"again": {(FrozenType("int"),)}},
        )
        self.assertEqual(report.warnings, [])

    def test_warns_when_recursive_instantiations_keep_growing(self):
        program = parse_program(
            """
            function grow<T>() {
                grow<Box<T>>()
            }

            function main() {
                grow<int>()
            }
            """
        )

        report = collect_generic_instantiations(program, max_type_depth=3)

        int_type = FrozenType("int")
        box_int = FrozenType("Box", (int_type,))
        box_box_int = FrozenType("Box", (box_int,))
        box_box_box_int = FrozenType("Box", (box_box_int,))

        self.assertEqual(
            report.instantiations,
            {
                "grow": {
                    (int_type,),
                    (box_int,),
                    (box_box_int,),
                    (box_box_box_int,),
                },
            },
        )
        self.assertEqual(
            report.warnings,
            [
                "stopped expanding grow<Box<Box<Box<int>>>> because its type depth exceeded 3",
            ],
        )


if __name__ == "__main__":
    unittest.main()
