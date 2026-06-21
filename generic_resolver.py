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
    ReturnStmt,
    StringLiteral,
    StructDecl,
    StructLiteral,
    Type,
    VarDecl,
    WhileStmt,
)

class _GenericResolver:
    def __init__(self, program: dict[str, StructDecl | FunctionDecl]):
        self.program = program

    def resolve(self) -> dict[str, StructDecl | FunctionDecl]:
        for decl in self.program.values():
            if isinstance(decl, FunctionDecl):
                self._resolve_function(decl)
        return self.program

    def _resolve_function(self, function: FunctionDecl) -> None:
        var_types = {param.name: param.type for param in function.parameters}
        function.body.statements = [
            self._resolve_statement(stmt, function, var_types)
            for stmt in function.body.statements
        ]

    def _resolve_statement(self, stmt, function: FunctionDecl, var_types: dict[str, Type]):
        def get_expression_type(expr: FieldAccess|Identifier) -> Type:
            from type_compiler import get_or_make_generic_expanded_struct
            if isinstance(expr, Identifier):
                return var_types.get(expr.name)
            if isinstance(expr, FieldAccess):
                target_type = get_expression_type(expr.target)
                if target_type.name == "Pointer":
                    target_type = target_type.subtypes[0]
                cls = get_or_make_generic_expanded_struct(self.program, target_type)
                for field in cls.fields:
                    if field.name == expr.field:
                        return field.type
        if isinstance(stmt, VarDecl):
            stmt.value = self._resolve_expression(stmt.value, function, var_types, stmt.type)
            var_types[stmt.name] = stmt.type
            return stmt

        if isinstance(stmt, Assignment):
            expected_type = get_expression_type(stmt.target)
            stmt.value = self._resolve_expression(stmt.value, function, var_types, expected_type)
            return stmt

        if isinstance(stmt, ReturnStmt):
            stmt.value = self._resolve_expression(stmt.value, function, var_types, function.return_type)
            return stmt

        if isinstance(stmt, WhileStmt):
            stmt.condition = self._resolve_expression(
                stmt.condition,
                function,
                var_types,
                Type(name="bool"),
            )
            inner_var_types = dict(var_types)
            stmt.body.statements = [
                self._resolve_statement(inner_stmt, function, inner_var_types)
                for inner_stmt in stmt.body.statements
            ]
            return stmt

        return self._resolve_expression(stmt, function, var_types, None)

    def _resolve_expression(
        self,
        expr,
        function: FunctionDecl,
        var_types: dict[str, Type],
        expected_type: Type | None,
    ):
        if expr is None:
            return None

        if isinstance(expr, BinaryExpr):
            expr.left = self._resolve_expression(expr.left, function, var_types, None)
            expr.right = self._resolve_expression(expr.right, function, var_types, None)
            return expr

        if isinstance(expr, IfExpr):
            expr.condition = self._resolve_expression(
                expr.condition,
                function,
                var_types,
                Type(name="bool"),
            )
            expr.then_branch = self._resolve_expression(
                expr.then_branch,
                function,
                var_types,
                expected_type,
            )
            expr.else_branch = self._resolve_expression(
                expr.else_branch,
                function,
                var_types,
                expected_type,
            )
            return expr

        if isinstance(expr, StructLiteral):
            field_types = self._struct_field_types(expr.type.name)
            for field in expr.fields:
                field.value = self._resolve_expression(
                    field.value,
                    function,
                    var_types,
                    field_types.get(field.name),
                )
            return expr

        if isinstance(expr, FieldAccess):
            expr.target = self._resolve_expression(expr.target, function, var_types, None)
            return expr

        if isinstance(expr, GenericFunctionCall):
            expr.arguments = [
                self._resolve_expression(arg, function, var_types, None)
                for arg in expr.arguments
            ]
            if not expr.type_arguments:
                callee = self.program.get(expr.name)
                if isinstance(callee, FunctionDecl):
                    expr.type_arguments = self._infer_type_arguments(
                        callee,
                        expr.arguments,
                        function,
                        var_types,
                        expected_type,
                    )
            return expr

        if isinstance(expr, FunctionCall):
            callee = self.program.get(expr.name)
            is_generic = isinstance(callee, FunctionDecl) and bool(callee.type_parameters)
            parameters = callee.parameters if isinstance(callee, FunctionDecl) else []
            expr.arguments = [
                self._resolve_expression(
                    arg,
                    function,
                    var_types,
                    None if is_generic or index >= len(parameters) else parameters[index].type,
                )
                for index, arg in enumerate(expr.arguments)
            ]

            if is_generic:
                return GenericFunctionCall(
                    name=expr.name,
                    arguments=expr.arguments,
                    type_arguments=self._infer_type_arguments(
                        callee,
                        expr.arguments,
                        function,
                        var_types,
                        expected_type,
                    ),
                )

        return expr

    def _infer_type_arguments(
        self,
        callee: FunctionDecl,
        arguments: list,
        scope: FunctionDecl,
        var_types: dict[str, Type],
        expected_type: Type | None,
    ) -> list[Type]:
        type_map: dict[str, Type] = {}
        type_parameters = set(callee.type_parameters)

        if expected_type is not None:
            self._unify_type(callee.return_type, expected_type, type_parameters, type_map)

        for param, argument in zip(callee.parameters, arguments):
            argument_type = self._get_expression_type(scope, argument, var_types)
            if argument_type is not None:
                self._unify_type(param.type, argument_type, type_parameters, type_map)

        return [
            type_map.get(type_parameter, Type(name=type_parameter))
            for type_parameter in callee.type_parameters
        ]

    def _unify_type(
        self,
        pattern: Type,
        actual: Type,
        type_parameters: set[str],
        type_map: dict[str, Type],
    ) -> None:
        if pattern.name in type_parameters:
            type_map.setdefault(pattern.name, actual)
            return

        if pattern.name != actual.name:
            return

        pattern_subtypes = pattern.subtypes or []
        actual_subtypes = actual.subtypes or []
        for pattern_subtype, actual_subtype in zip(pattern_subtypes, actual_subtypes):
            self._unify_type(pattern_subtype, actual_subtype, type_parameters, type_map)

    def _get_expression_type(
        self,
        scope: FunctionDecl,
        expr,
        var_types: dict[str, Type],
    ) -> Type | None:
        if isinstance(expr, Identifier):
            return var_types.get(expr.name)
        if isinstance(expr, IntLiteral):
            return Type(name="int")
        if isinstance(expr, StringLiteral):
            return Type(name="string")
        if isinstance(expr, BinaryExpr):
            if expr.op in {"<", ">", "<=", ">=", "==", "!="}:
                return Type(name="bool")
            return self._get_expression_type(scope, expr.left, var_types)
        if isinstance(expr, IfExpr):
            return self._get_expression_type(scope, expr.then_branch, var_types)
        if isinstance(expr, StructLiteral):
            return expr.type
        if isinstance(expr, Assignment):
            return self._get_expression_type(scope, expr.value, var_types)
        if isinstance(expr, GenericFunctionCall):
            callee = self.program.get(expr.name)
            if isinstance(callee, FunctionDecl):
                type_map = dict(zip(callee.type_parameters, expr.type_arguments))
                return self._substitute_type(callee.return_type, type_map)
        if isinstance(expr, FunctionCall):
            callee = self.program.get(expr.name)
            if isinstance(callee, FunctionDecl):
                return callee.return_type
        return None

    def _substitute_type(self, type_: Type, type_map: dict[str, Type]) -> Type:
        if type_.name in type_map:
            return type_map[type_.name]
        if not type_.subtypes:
            return Type(name=type_.name)
        return Type(
            name=type_.name,
            subtypes=[self._substitute_type(subtype, type_map) for subtype in type_.subtypes],
        )

    def _struct_field_types(self, name: str) -> dict[str, Type]:
        decl = self.program.get(name)
        if not isinstance(decl, StructDecl):
            return {}
        return {field.name: field.type for field in decl.fields}
