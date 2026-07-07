import unittest

from ast_nodes import (
    Assignment,
    BinaryExpr,
    Block,
    FieldAccess,
    FieldAssignment,
    FunctionCall,
    FunctionDecl,
    GenericFunctionCall,
    Identifier,
    IfExpr,
    IntLiteral,
    PassValueFromBlock,
    ReturnStmt,
    StringLiteral,
    StructDecl,
    StructLiteral,
    Type,
    VarDecl,
    WhileStmt,
)
from brosky_parser import ParseError, parse_program
from tests.test_settings import TEST_PROGRAM




class ParserTest(unittest.TestCase):
    def test_parse_program_top_level_declarations(self):
        program = parse_program(TEST_PROGRAM)

        self.assertEqual(
            list(program),
            ["Person", "add", "generic_add", "generic_print", "generic_multiply", "main"],
        )
        self.assertIsInstance(program["Person"], StructDecl)
        self.assertIsInstance(program["add"], FunctionDecl)
        self.assertIsInstance(program["generic_add"], FunctionDecl)
        self.assertIsInstance(program["generic_print"], FunctionDecl)
        self.assertIsInstance(program["generic_multiply"], FunctionDecl)
        self.assertIsInstance(program["main"], FunctionDecl)

    def test_parse_struct_and_regular_function(self):
        program = parse_program(TEST_PROGRAM)

        self.assertEqual(
            program["Person"],
            StructDecl(
                name="Person",
                fields=[
                    VarDecl(name="name", type=Type(name="string"), value=None),
                    VarDecl(name="age", type=Type(name="int"), value=IntLiteral(value=42)),
                ],
                methods=[],
                type_parameters=[],
            ),
        )
        self.assertEqual(
            program["add"],
            FunctionDecl(
                name="add",
                return_type=Type(name="int"),
                parameters=[
                    VarDecl(name="a", type=Type(name="int"), value=None),
                    VarDecl(name="b", type=Type(name="int"), value=None),
                ],
                body=program["add"].body,
            ),
        )
        self.assertEqual(
            program["add"].body.statements,
            [
                ReturnStmt(
                    value=BinaryExpr(
                        left=Identifier(name="a"),
                        op="+",
                        right=Identifier(name="b"),
                    )
                )
            ],
        )

    def test_parse_generic_function_declaration(self):
        program = parse_program(TEST_PROGRAM)
        generic_add = program["generic_add"]

        self.assertEqual(generic_add.type_parameters, ["T"])
        self.assertEqual(generic_add.return_type, Type(name="T"))
        self.assertEqual(
            generic_add.parameters,
            [
                VarDecl(name="a", type=Type(name="T"), value=None),
                VarDecl(name="b", type=Type(name="T"), value=None),
            ],
        )
        self.assertEqual(
            generic_add.body.statements,
            [
                GenericFunctionCall(
                    name="generic_add",
                    type_arguments=[Type(name="Person")],
                    arguments=[
                        StructLiteral(
                            type=Type(name="Person"),
                            fields=[
                                FieldAssignment(name="name", value=StringLiteral(value="John")),
                                FieldAssignment(name="age", value=IntLiteral(value=30)),
                            ],
                        ),
                        StructLiteral(
                            type=Type(name="Person"),
                            fields=[
                                FieldAssignment(name="name", value=StringLiteral(value="Jane")),
                                FieldAssignment(name="age", value=IntLiteral(value=25)),
                            ],
                        ),
                    ],
                ),
                ReturnStmt(
                    value=BinaryExpr(
                        left=Identifier(name="a"),
                        op="+",
                        right=Identifier(name="b"),
                    )
                )
            ],
        )

    def test_parse_main_body_in_source_order(self):
        program = parse_program(TEST_PROGRAM)
        statements = program["main"].body.statements

        self.assertEqual(
            [type(statement) for statement in statements],
            [
                VarDecl,
                VarDecl,
                VarDecl,
                VarDecl,
                VarDecl,
                WhileStmt,
                Assignment,
                Assignment,
                VarDecl,
                VarDecl,
                VarDecl,
                VarDecl,
            ],
        )

        self.assertEqual(
            statements[0],
            VarDecl(
                name="person",
                type=Type(name="Person"),
                value=StructLiteral(
                    type=Type(name="Person"),
                    fields=[
                        FieldAssignment(name="name", value=StringLiteral(value="John")),
                        FieldAssignment(name="age", value=IntLiteral(value=30)),
                    ],
                ),
            ),
        )
        self.assertEqual(
            statements[5],
            WhileStmt(
                condition=BinaryExpr(
                    left=Identifier(name="a"),
                    op="<",
                    right=Identifier(name="b"),
                ),
                body=statements[5].body,
            ),
        )
        self.assertEqual(
            statements[5].body.statements,
            [
                Assignment(
                    target=Identifier(name="a"),
                    value=BinaryExpr(
                        left=Identifier(name="a"),
                        op="+",
                        right=IntLiteral(value=1),
                    ),
                )
            ],
        )

    def test_parse_if_expression_and_calls(self):
        program = parse_program(TEST_PROGRAM)
        statements = program["main"].body.statements

        self.assertEqual(
            statements[7],
            Assignment(
                target=Identifier(name="a"),
                value=IfExpr(
                    condition=BinaryExpr(
                        left=Identifier(name="a"),
                        op=">",
                        right=Identifier(name="b"),
                    ),
                    then_branch=Block(
                        statements=[
                            PassValueFromBlock(value=Identifier(name="c")),
                        ]
                    ),
                    else_branch=Block(
                        statements=[
                            PassValueFromBlock(value=Identifier(name="d")),
                        ]
                    ),
                ),
            ),
        )
        self.assertEqual(
            statements[8],
            VarDecl(
                name="e",
                type=Type(name="int"),
                value=FunctionCall(
                    name="add",
                    arguments=[Identifier(name="a"), Identifier(name="d")],
                ),
            ),
        )
        self.assertEqual(
            statements[9],
            VarDecl(
                name="f",
                type=Type(name="int"),
                value=GenericFunctionCall(
                    name="generic_add",
                    type_arguments=[Type(name="int")],
                    arguments=[Identifier(name="c"), Identifier(name="d")],
                ),
            ),
        )
        self.assertEqual(
            statements[10],
            VarDecl(
                name="g",
                type=Type(name="string"),
                value=GenericFunctionCall(
                    name="generic_add",
                    type_arguments=[Type(name="string")],
                    arguments=[StringLiteral(value="hello"), StringLiteral(value="world")],
                ),
            ),
        )
        self.assertEqual(
            statements[11],
            VarDecl(
                name="h",
                type=Type(name="int"),
                value=GenericFunctionCall(
                    name="generic_multiply",
                    type_arguments=[Type(name="int")],
                    arguments=[Identifier(name="c"), Identifier(name="d")],
                ),
            ),
        )

    def test_parse_field_access_expression(self):
        program = parse_program(
            """
            struct Person {
                name string
            }

            function main() {
                var person Person = Person{name: "John"}
                var name string = person.name
            }
            """
        )

        self.assertEqual(
            program["main"].body.statements[1].value,
            FieldAccess(target=Identifier(name="person"), field="name"),
        )

    def test_reports_parse_error_location(self):
        with self.assertRaises(ParseError) as context:
            parse_program("function main( {")

        self.assertIn(f"Expected identifier", str(context.exception))


if __name__ == "__main__":
    unittest.main()
