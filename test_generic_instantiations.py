from pathlib import Path
import unittest

from brosky_parser import parse_file, parse_program
from generic_instantiations import collect_generic_instantiations
from test_settings import test_file


ROOT = Path(__file__).parent


class GenericInstantiationTest(unittest.TestCase):
    def test_collects_recursive_instantiations_from_main_code(self):
        program = parse_file(test_file)

        report = collect_generic_instantiations(program)

        self.assertEqual(
            report.formatted_lines(),
            [
                "generic_add:",
                "  - generic_add<Person>",
                "  - generic_add<int>",
                "  - generic_add<string>",
                "generic_multiply:",
                "  - generic_multiply<int>",
                "generic_print:",
                "  - generic_print<int>",
            ],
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
            report.formatted_lines(),
            [
                "again:",
                "  - again<int>",
            ],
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

        self.assertIn("  - grow<int>", report.formatted_lines())
        self.assertIn("  - grow<Box<int>>", report.formatted_lines())
        self.assertIn("  - grow<Box<Box<int>>>", report.formatted_lines())
        self.assertEqual(
            report.warnings,
            [
                "stopped expanding grow<Box<Box<Box<int>>>> because its type depth exceeded 3",
            ],
        )


if __name__ == "__main__":
    unittest.main()
