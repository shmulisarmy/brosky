from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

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


from generic_resolver import _GenericResolver


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int
    column: int


class ParseError(SyntaxError):
    pass


_TWO_CHAR_TOKENS = {"<=", ">=", "==", "!=", "<<"}
_SINGLE_CHAR_TOKENS = set("{}(),.:=+-*/<>$")
_PRECEDENCE = {
    "==": 1,
    "!=": 1,
    "<": 1,
    ">": 1,
    "<=": 1,
    ">=": 1,
    "+": 2,
    "-": 2,
    "*": 3,
    "/": 3,
}


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    index = 0
    line = 1
    column = 1

    while index < len(source):
        char = source[index]

        if char in " \t\r":
            index += 1
            column += 1
            continue

        if char == "\n":
            tokens.append(Token("NEWLINE", char, line, column))
            index += 1
            line += 1
            column = 1
            continue

        if char == ";":
            tokens.append(Token("NEWLINE", char, line, column))
            index += 1
            column += 1
            continue

        if source.startswith("//", index):
            while index < len(source) and source[index] != "\n":
                index += 1
                column += 1
            continue

        if char == "#":
            while index < len(source) and source[index] != "\n":
                index += 1
                column += 1
            continue

        if char.isdigit():
            start_index = index
            start_column = column
            while index < len(source) and source[index].isdigit():
                index += 1
                column += 1
            tokens.append(Token("INT", source[start_index:index], line, start_column))
            continue

        if char == '"':
            start_column = column
            index += 1
            column += 1
            value = ""
            while index < len(source):
                char = source[index]
                if char == '"':
                    index += 1
                    column += 1
                    tokens.append(Token("STRING", value, line, start_column))
                    break
                if char == "\n":
                    raise ParseError(f"Unterminated string at line {line}, column {start_column}")
                if char == "\\":
                    if index + 1 >= len(source):
                        raise ParseError(f"Unterminated escape at line {line}, column {column}")
                    escape = source[index + 1]
                    value += {
                        "n": "\n",
                        "r": "\r",
                        "t": "\t",
                        '"': '"',
                        "\\": "\\",
                    }.get(escape, escape)
                    index += 2
                    column += 2
                    continue
                value += char
                index += 1
                column += 1
            else:
                raise ParseError(f"Unterminated string at line {line}, column {start_column}")
            continue

        if char.isalpha() or char == "_":
            start_index = index
            start_column = column
            while index < len(source) and (source[index].isalnum() or source[index] == "_"):
                index += 1
                column += 1
            tokens.append(Token("IDENT", source[start_index:index], line, start_column))
            continue

        two_char = source[index : index + 2]
        if two_char in _TWO_CHAR_TOKENS:
            tokens.append(Token(two_char, two_char, line, column))
            index += 2
            column += 2
            continue

        if char in _SINGLE_CHAR_TOKENS:
            tokens.append(Token(char, char, line, column))
            index += 1
            column += 1
            continue

        raise ParseError(f"Unexpected character {char!r} at line {line}, column {column}")

    tokens.append(Token("EOF", "", line, column))
    return tokens


def parse_program(source: str) -> dict[str, StructDecl | FunctionDecl]:
    return Parser(source).parse_program()


def parse_file(path: str | Path) -> dict[str, StructDecl | FunctionDecl]:
    return parse_program(Path(path).read_text())


class Parser:
    def __init__(self, source: str):
        self.tokens = tokenize(source)
        self.position = 0

    def parse_program(self) -> dict[str, StructDecl | FunctionDecl]:
        program: dict[str, StructDecl | FunctionDecl] = {}
        self._skip_newlines()

        while not self._at("EOF"):
            decl = self._parse_top_level_decl()
            if isinstance(decl, StructDecl):
                for method in decl.methods:
                    method.parameters.insert(0, VarDecl(name="this", type=Type(name=decl.name), value=None))
                    program[f"{decl.name}.{method.name}"] = method
            if decl.name in program:
                self._error(f"Duplicate top-level declaration {decl.name!r}")
            program[decl.name] = decl
            self._skip_newlines()

        return _GenericResolver(program).resolve()

    def _parse_top_level_decl(self) -> StructDecl | FunctionDecl:
        if self._at_keyword("struct"):
            return self._parse_struct_decl()
        if self._at_keyword("function"):
            return self._parse_function_decl()
        self._error("Expected struct or function declaration")

    def _parse_struct_decl(self) -> StructDecl:
        self._expect_keyword("struct")
        name = self._expect_identifier()
        type_parameters = []
        if self._match("<"):
            while not self._match(">"):
                type_parameters.append(self._expect_identifier())
                if not self._match(","):
                    break
            self._expect(">")
        self._expect("{")
        fields: list[VarDecl] = []
        self._skip_newlines()
        methods: list[FunctionDecl] = []

        while not self._at("}"):
            if self._peek(1).value == "(":
                methods.append(self._parse_function_decl_post_keyword())
                self._skip_newlines()
                continue
            field_name = self._expect_identifier()
            field_type = self._parse_type()
            value = None
            if self._match("="):
                value = self._parse_expression()
            fields.append(VarDecl(name=field_name, type=field_type, value=value))
            self._skip_newlines()

        self._expect("}")
        return StructDecl(name=name, fields=fields, methods=methods, type_parameters=type_parameters)

    def _parse_function_decl(self) -> FunctionDecl:
        self._expect_keyword("function")
        return self._parse_function_decl_post_keyword()
    def _parse_function_decl_post_keyword(self) -> FunctionDecl:
        name = self._expect_identifier()
        on_type = False
        if self._match("."):
            on_type = name
            name += "." + self._expect_identifier()
        type_parameters = self._parse_type_parameters()
        self._expect("(")
        parameters = self._parse_parameters()
        if on_type:
            parameters.insert(0, VarDecl(name="this", type=Type(name=on_type), value=None))
        self._expect(")")

        return_type = Type(name="void")
        if not self._at("{"):
            return_type = self._parse_type()

        body = self._parse_block()
        return FunctionDecl(
            name=name,
            return_type=return_type,
            parameters=parameters,
            type_parameters=type_parameters,
            body=body,
        )

    def _parse_type_parameters(self) -> list[str]:
        if not self._match("<"):
            return []

        parameters: list[str] = []
        if self._match(">"):
            return parameters

        while True:
            parameters.append(self._expect_identifier())
            if not self._match(","):
                break
        self._expect(">")
        return parameters

    def _parse_parameters(self) -> list[VarDecl]:
        parameters: list[VarDecl] = []
        self._skip_newlines()
        if self._at(")"):
            return parameters

        while True:
            name = self._expect_identifier()
            type_ = self._parse_type(allow_inference_marker=True)
            parameters.append(VarDecl(name=name, type=type_, value=None))
            self._skip_newlines()
            if not self._match(","):
                break
            self._skip_newlines()

        return parameters

    def _parse_block(self) -> Block:
        self._expect("{")
        statements = self._parse_block_statements()
        self._expect("}")
        return Block(statements=statements)

    def _parse_block_statements(self) -> list:
        statements = []
        self._skip_newlines()

        while not self._at("}"):
            if self._at("EOF"):
                self._error("Expected } before end of file")
            statements.append(self._parse_statement())
            self._skip_newlines()

        return statements

    def _parse_statement(self):
        if self._current().value == "<<":
            self._advance()
            return PassValueFromBlock(value=self._parse_expression())
        if self._at_keyword("var"):
            return self._parse_var_decl()
        if self._at_keyword("while"):
            return self._parse_while_stmt()
        if self._at_keyword("return"):
            self._advance()
            if self._current().value == ";":
                self._advance()
                return ReturnStmt(value=None)
            return ReturnStmt(value=self._parse_expression())
        expr = self._parse_expression()
        if self._at("="):
            target = expr
            self._expect("=")
            return Assignment(target=target, value=self._parse_expression())
        else:
            assert isinstance(expr, (FunctionCall, GenericFunctionCall, IfExpr)), f"Unknown expression type: {expr} at {self._current().line}:{self._current().column}"
            return expr

    def _parse_var_decl(self) -> VarDecl:
        self._expect_keyword("var")
        name = self._expect_identifier()
        type_ = self._parse_type()
        value = None
        if self._match("="):
            value = self._parse_expression()
        return VarDecl(name=name, type=type_, value=value)

    def _parse_while_stmt(self) -> WhileStmt:
        self._expect_keyword("while")
        if self._match("("):
            condition = self._parse_expression()
            self._expect(")")
        else:
            condition = self._parse_expression()
        return WhileStmt(condition=condition, body=self._parse_block())

    def _parse_expression(self, min_precedence: int = 0):
        self._skip_newlines()
        left = self._parse_primary()

        while self._match("."):
            left = FieldAccess(target=left, field=self._expect_identifier())

        while True:
            self._skip_newlines()
            token = self._current()
            precedence = _PRECEDENCE.get(token.kind)
            if precedence is None or precedence < min_precedence:
                break

            op = self._advance().value
            right = self._parse_expression(precedence + 1)
            left = BinaryExpr(left=left, op=op, right=right)

        return left

    def _parse_primary(self):
        self._skip_newlines()

        if self._at_keyword("if"):
            return self._parse_if_expr()

        if self._at("INT"):
            return IntLiteral(value=int(self._advance().value))

        if self._at("STRING"):
            return StringLiteral(value=self._advance().value)

        if self._match("("):
            expr = self._parse_expression()
            self._expect(")")
            return expr

        if self._at("IDENT"):
            name = self._advance().value

            if self._at("<") and self._looks_like_generic_call():
                type_arguments = self._parse_type_argument_list()
                arguments = self._parse_call_arguments()
                return GenericFunctionCall(
                    name=name,
                    arguments=arguments,
                    type_arguments=type_arguments,
                )

            if self._at("("):
                return FunctionCall(name=name, arguments=self._parse_call_arguments())

            if self._at("{") and self._looks_like_struct_literal():
                return StructLiteral(
                    type=Type(name=name),
                    fields=self._parse_struct_literal_fields(),
                )

            return Identifier(name=name)

        self._error(f"Expected expression instead of {self._current().value}")

    def _parse_if_expr(self) -> IfExpr:
        self._expect_keyword("if")
        condition = self._parse_expression()
        then_branch = self._parse_block()
        if self._current().value == "else":
            self._advance()
            else_branch = self._parse_block()
        else:
            else_branch = None
        return IfExpr(condition=condition, then_branch=then_branch, else_branch=else_branch)

    def _parse_expression_block(self):
        self._expect("{")
        self._skip_newlines()
        expr = self._parse_expression()
        self._skip_newlines()
        self._expect("}")
        return expr

    def _parse_call_arguments(self) -> list:
        self._expect("(")
        arguments = []
        self._skip_newlines()
        if self._match(")"):
            return arguments

        while True:
            arguments.append(self._parse_expression())
            self._skip_newlines()
            if not self._match(","):
                break
            self._skip_newlines()

        self._expect(")")
        return arguments

    def _parse_struct_literal_fields(self) -> list[FieldAssignment]:
        self._expect("{")
        fields: list[FieldAssignment] = []
        self._skip_newlines()
        if self._match("}"):
            return fields

        while True:
            name = self._expect_identifier()
            self._expect(":")
            value = self._parse_expression()
            fields.append(FieldAssignment(name=name, value=value))
            self._skip_newlines()
            if not self._match(","):
                break
            self._skip_newlines()
            if self._at("}"):
                break

        self._expect("}")
        return fields

    def _parse_type(self, allow_inference_marker: bool = False) -> Type:
        dollarSign = False
        if self._current().value == "$":
            if not allow_inference_marker:
                self._error(
                    "$ inference markers are only allowed in function "
                    "parameter types"
                )
            dollarSign = True
            self._advance()
        name = self._expect_identifier()
        subtypes = None
        if self._match("<"):
            subtypes = []
            if not self._at(">"):
                while True:
                    subtypes.append(
                        self._parse_type(
                            allow_inference_marker=allow_inference_marker
                        )
                    )
                    if not self._match(","):
                        break
            self._expect(">")
        return Type(name=name, subtypes=subtypes, dollarSign=dollarSign)

    def _parse_type_argument_list(self) -> list[Type]:
        self._expect("<")
        arguments: list[Type] = []
        if self._match(">"):
            return arguments

        while True:
            arguments.append(self._parse_type())
            if not self._match(","):
                break
        self._expect(">")
        return arguments

    def _looks_like_generic_call(self) -> bool:
        depth = 0
        index = self.position

        while index < len(self.tokens):
            kind = self.tokens[index].kind
            if kind == "NEWLINE":
                index += 1
                continue
            if kind == "<":
                depth += 1
            elif kind == ">":
                depth -= 1
                if depth == 0:
                    index += 1
                    while self.tokens[index].kind == "NEWLINE":
                        index += 1
                    return self.tokens[index].kind == "("
            elif kind in {"EOF", "{", "}", ")"}:
                return False
            index += 1

        return False

    def _looks_like_struct_literal(self) -> bool:
        index = self.position + 1
        while self.tokens[index].kind == "NEWLINE":
            index += 1

        if self.tokens[index].kind == "}":
            return True

        if self.tokens[index].kind != "IDENT":
            return False

        index += 1
        while self.tokens[index].kind == "NEWLINE":
            index += 1

        return self.tokens[index].kind == ":"

    def _skip_newlines(self) -> None:
        while self._at("NEWLINE"):
            self._advance()

    def _at(self, kind: str) -> bool:
        return self._current().kind == kind

    def _at_keyword(self, value: str) -> bool:
        token = self._current()
        return token.kind == "IDENT" and token.value == value

    def _match(self, kind: str) -> bool:
        if self._at(kind):
            self._advance()
            return True
        return False

    def _expect(self, kind: str) -> Token:
        if not self._at(kind):
            self._error(f"Expected {kind!r}")
        return self._advance()

    def _expect_keyword(self, value: str) -> Token:
        if not self._at_keyword(value):
            self._error(f"Expected keyword {value!r}")
        return self._advance()

    def _expect_identifier(self) -> str:
        if not self._at("IDENT"):
            self._error("Expected identifier")
        return self._advance().value

    def _current(self) -> Token:
        return self.tokens[self.position]

    def _peek(self, offset: int = 1) -> Token:
        return self.tokens[self.position + offset]

    def _advance(self) -> Token:
        token = self._current()
        self.position += 1
        return token

    def _error(self, message: str) -> None:
        token = self._current()
        raise ParseError(f"{message} at line main.code:{token.line}:{token.column}")


