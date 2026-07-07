from __future__ import annotations

from copy import deepcopy

from ast_nodes import (
    Assignment,
    BinaryExpr,
    Block,
    FieldAccess,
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


class GenericInferenceError(TypeError):
    pass


def get_marked_type_paths(
    type_: Type,
    current_path: list[int] | None = None,
) -> list[list[int]]:
    """Return subtype paths for every `$`-marked node in a type pattern."""
    current_path = [] if current_path is None else current_path
    paths: list[list[int]] = []
    if type_.dollarSign:
        paths.append(current_path)
    for index, subtype in enumerate(type_.subtypes or []):
        paths.extend(get_marked_type_paths(subtype, current_path + [index]))
    return paths


def collect_parameter_inference_paths(function: FunctionDecl) -> list[list[int]]:
    """Prefix marked type paths with the parameter index that owns the type."""
    paths: list[list[int]] = []
    for parameter_index, parameter in enumerate(function.parameters):
        paths.extend(
            get_marked_type_paths(parameter.type, current_path=[parameter_index])
        )
    return paths


def get_type_at_path(type_: Type, path: list[int]) -> Type:
    current = type_
    for subtype_index in path:
        subtypes = current.subtypes or []
        if subtype_index >= len(subtypes):
            raise GenericInferenceError(
                f"Cannot follow subtype path {path}: {current.name} has "
                f"{len(subtypes)} subtype(s)"
            )
        current = subtypes[subtype_index]
    return current


class _GenericResolver:
    def __init__(self, program: dict[str, StructDecl | FunctionDecl]):
        self.program = program

    def resolve(self) -> dict[str, StructDecl | FunctionDecl]:
        for decl in self.program.values():
            if isinstance(decl, FunctionDecl):
                if decl.type_parameters:
                    paths = collect_parameter_inference_paths(decl)
                    for path in paths:
                        marked_type = get_type_at_path(
                            decl.parameters[path[0]].type,
                            path[1:],
                        )
                        if marked_type.name not in decl.type_parameters:
                            raise GenericInferenceError(
                                f"${marked_type.name} at path {path} is not a type "
                                f"parameter of {decl.name}"
                            )
                    decl.dollar_sign_paths = paths

        for decl in self.program.values():
            if isinstance(decl, FunctionDecl):
                self._resolve_function(decl)
        return self.program

    def _resolve_function(self, function: FunctionDecl) -> None:
        var_types = {param.name: param.type for param in function.parameters}
        self._resolve_block(function.body, function, var_types)

    def _resolve_block(
        self,
        block: Block,
        function: FunctionDecl,
        var_types: dict[str, Type],
    ) -> Block:
        block.statements = [
            self._resolve_statement(statement, function, var_types)
            for statement in block.statements
        ]
        return block

    def _resolve_statement(
        self,
        statement,
        function: FunctionDecl,
        var_types: dict[str, Type],
    ):
        match statement:
            case VarDecl():
                statement.value = self._resolve_expression(
                    statement.value,
                    function,
                    var_types,
                    statement.type,
                )
                var_types[statement.name] = statement.type
                return statement

            case Assignment():
                statement.target = self._resolve_expression(
                    statement.target,
                    function,
                    var_types,
                    None,
                )
                expected_type = self._get_expression_type(
                    function,
                    statement.target,
                    var_types,
                )
                statement.value = self._resolve_expression(
                    statement.value,
                    function,
                    var_types,
                    expected_type,
                )
                return statement

            case ReturnStmt():
                statement.value = self._resolve_expression(
                    statement.value,
                    function,
                    var_types,
                    function.return_type,
                )
                return statement

            case WhileStmt():
                statement.condition = self._resolve_expression(
                    statement.condition,
                    function,
                    var_types,
                    Type(name="bool"),
                )
                statement.body = self._resolve_block(
                    statement.body,
                    function,
                    dict(var_types),
                )
                return statement

            case PassValueFromBlock():
                statement.value = self._resolve_expression(
                    statement.value,
                    function,
                    var_types,
                    None,
                )
                return statement

        return self._resolve_expression(statement, function, var_types, None)

    def _resolve_expression(
        self,
        expression,
        function: FunctionDecl,
        var_types: dict[str, Type],
        expected_type: Type | None,
    ):
        if expression is None:
            return None

        if isinstance(expression, Block):
            return self._resolve_block(expression, function, dict(var_types))

        if isinstance(expression, Identifier):
            # expression.resolved_type = var_types.get(expression.name)
            return expression

        if isinstance(expression, BinaryExpr):
            expression.left = self._resolve_expression(
                expression.left,
                function,
                var_types,
                None,
            )
            expression.right = self._resolve_expression(
                expression.right,
                function,
                var_types,
                None,
            )
            return expression

        if isinstance(expression, IfExpr):
            expression.condition = self._resolve_expression(
                expression.condition,
                function,
                var_types,
                Type(name="bool"),
            )
            expression.then_branch = self._resolve_expression(
                expression.then_branch,
                function,
                dict(var_types),
                expected_type,
            )
            expression.else_branch = self._resolve_expression(
                expression.else_branch,
                function,
                dict(var_types),
                expected_type,
            )
            return expression

        if isinstance(expression, StructLiteral):
            field_types = self._struct_field_types(expression.type.name)
            for field in expression.fields:
                field.value = self._resolve_expression(
                    field.value,
                    function,
                    var_types,
                    field_types.get(field.name),
                )
            return expression

        if isinstance(expression, FieldAccess):
            expression.target = self._resolve_expression(
                expression.target,
                function,
                var_types,
                None,
            )
            return expression

        if isinstance(expression, GenericFunctionCall):
            callee = self.program.get(expression.name)
            assert isinstance(callee, FunctionDecl), f"Function {expression.name} not found"

            if len(expression.arguments) != len(callee.parameters):
                raise GenericInferenceError(
                    f"Function {callee.name} expects {len(callee.parameters)} "
                    f"argument(s), got {len(expression.arguments)}"
                )

            if expression.type_arguments:
                if len(expression.type_arguments) != len(callee.type_parameters):
                    raise GenericInferenceError(
                        f"Generic function {callee.name} expects "
                        f"{len(callee.type_parameters)} type argument(s), got "
                        f"{len(expression.type_arguments)}"
                    )
                type_map = dict(
                    zip(callee.type_parameters, expression.type_arguments)
                )
                expression.arguments = [
                    self._resolve_expression(
                        argument,
                        function,
                        var_types,
                        self._substitute_type(parameter.type, type_map),
                    )
                    for parameter, argument in zip(
                        callee.parameters,
                        expression.arguments,
                    )
                ]
                return expression

            expression.arguments = [
                self._resolve_expression(argument, function, var_types, None)
                for argument in expression.arguments
            ]
            expression.type_arguments = self._infer_type_arguments(
                callee,
                expression.arguments,
                function,
                var_types,
            )
            return expression

        if isinstance(expression, FunctionCall):
            callee = self.program.get(expression.name)
            assert isinstance(callee, FunctionDecl), f"Function {expression.name} not found"
            if not isinstance(callee, FunctionDecl):
                return expression

            if len(expression.arguments) != len(callee.parameters):
                raise GenericInferenceError(
                    f"Function {callee.name} expects {len(callee.parameters)} "
                    f"argument(s), got {len(expression.arguments)}"
                )

            is_generic = bool(callee.type_parameters)
            expression.arguments = [
                self._resolve_expression(
                    argument,
                    function,
                    var_types,
                    None if is_generic else parameter.type,
                )
                for parameter, argument in zip(
                    callee.parameters,
                    expression.arguments,
                )
            ]

            if is_generic:
                return GenericFunctionCall(
                    name=expression.name,
                    arguments=expression.arguments,
                    type_arguments=self._infer_type_arguments(
                        callee,
                        expression.arguments,
                        function,
                        var_types,
                    ),
                )

        return expression

    def _infer_type_arguments(
        self,
        callee: FunctionDecl,
        arguments: list,
        scope: FunctionDecl,
        var_types: dict[str, Type],
    ) -> list[Type]:
        paths = callee.dollar_sign_paths
        if paths is None:
            paths = collect_parameter_inference_paths(callee)
            callee.dollar_sign_paths = paths

        argument_types = [
            self._get_expression_type(scope, argument, var_types)
            for argument in arguments
        ]
        type_map: dict[str, Type] = {}

        for path in paths:
            parameter_index = path[0]
            if parameter_index >= len(arguments):
                raise GenericInferenceError(
                    f"Inference path {path} for {callee.name} references missing "
                    f"parameter {parameter_index}"
                )

            actual_type = argument_types[parameter_index]
            if actual_type is None:
                raise GenericInferenceError(
                    f"Cannot infer generic arguments for {callee.name} from "
                    f"argument {parameter_index}"
                )

            subtype_path = path[1:]
            formal_node = get_type_at_path(
                callee.parameters[parameter_index].type,
                subtype_path,
            )
            actual_node = get_type_at_path(actual_type, subtype_path)
            self._bind_marked_type(
                callee,
                formal_node,
                actual_node,
                type_map,
                path,
            )

        unresolved = [
            type_parameter
            for type_parameter in callee.type_parameters
            if type_parameter not in type_map
        ]
        if unresolved:
            unresolved_names = ", ".join(unresolved)
            raise GenericInferenceError(
                f"Cannot infer type argument(s) {unresolved_names} for "
                f"{callee.name}; mark an inference position with $ or provide "
                f"explicit type arguments"
            )

        for parameter_index, (parameter, actual_type) in enumerate(
            zip(callee.parameters, argument_types)
        ):
            if actual_type is None:
                continue
            expected_type = self._substitute_type(parameter.type, type_map)
            # if expected_type != actual_type:
            #     raise GenericInferenceError(
            #         f"Generic inference for {callee.name} produced "
            #         f"{self._format_type(expected_type)} for parameter "
            #         f"{parameter_index}, but the argument has type "
            #         f"{self._format_type(actual_type)}"
            #     )

        return [deepcopy(type_map[name]) for name in callee.type_parameters]

    def _bind_marked_type(
        self,
        callee: FunctionDecl,
        formal: Type,
        actual: Type,
        type_map: dict[str, Type],
        path: list[int],
    ) -> None:
        if not formal.dollarSign:
            raise GenericInferenceError(
                f"Inference path {path} for {callee.name} does not point to a "
                f"$-marked type"
            )
        if formal.name not in callee.type_parameters:
            raise GenericInferenceError(
                f"${formal.name} at path {path} is not a type parameter of "
                f"{callee.name}"
            )

        formal_subtypes = formal.subtypes or []
        actual_subtypes = actual.subtypes or []
        if formal_subtypes:
            if len(formal_subtypes) != len(actual_subtypes):
                raise GenericInferenceError(
                    f"Cannot match {self._format_type(formal)} at path {path} "
                    f"with {self._format_type(actual)}: generic arity differs"
                )
            inferred = Type(name=actual.name)
        else:
            inferred = self._without_markers(actual)

        existing = type_map.get(formal.name)
        if existing is not None and existing != inferred:
            raise GenericInferenceError(
                f"Conflicting inference for {formal.name} in {callee.name}: "
                f"{self._format_type(existing)} versus "
                f"{self._format_type(inferred)}"
            )
        type_map[formal.name] = inferred

    def _get_expression_type(
        self,
        scope: FunctionDecl,
        expression,
        var_types: dict[str, Type],
    ) -> Type | None:
        if expression is None:
            return Type(name="void")
        if isinstance(expression, Identifier):
            return var_types.get(expression.name)
        if isinstance(expression, IntLiteral):
            return Type(name="int")
        if isinstance(expression, StringLiteral):
            return Type(name="string")
        if isinstance(expression, BinaryExpr):
            if expression.op in {"<", ">", "<=", ">=", "==", "!="}:
                return Type(name="bool")
            return self._get_expression_type(scope, expression.left, var_types)
        if isinstance(expression, IfExpr):
            return self._get_expression_type(
                scope,
                expression.then_branch,
                var_types,
            )
        if isinstance(expression, Block):
            block_var_types = dict(var_types)
            for statement in expression.statements:
                if isinstance(statement, VarDecl):
                    block_var_types[statement.name] = statement.type
            if expression.statements:
                last_statement = expression.statements[-1]
                if isinstance(last_statement, PassValueFromBlock):
                    return self._get_expression_type(
                        scope,
                        last_statement.value,
                        block_var_types,
                    )
            return Type(name="void")
        if isinstance(expression, StructLiteral):
            return expression.type
        if isinstance(expression, Assignment):
            return self._get_expression_type(scope, expression.value, var_types)
        if isinstance(expression, FieldAccess):
            target_type = self._get_expression_type(
                scope,
                expression.target,
                var_types,
            )
            if target_type is None:
                return None
            if target_type.name == "Pointer":
                target_type = (target_type.subtypes or [None])[0]
                if target_type is None:
                    return None
            struct = self._get_struct(target_type)
            return struct.get_field(expression.field).type
        if isinstance(expression, GenericFunctionCall):
            callee = self.program.get(expression.name)
            if isinstance(callee, FunctionDecl):
                type_map = dict(
                    zip(callee.type_parameters, expression.type_arguments)
                )
                return self._substitute_type(callee.return_type, type_map)
        if isinstance(expression, FunctionCall):
            callee = self.program.get(expression.name)
            if isinstance(callee, FunctionDecl) and not callee.type_parameters:
                return callee.return_type
        return None

    def _get_struct(self, type_: Type) -> StructDecl:
        declaration = self.program.get(type_.name)
        if not isinstance(declaration, StructDecl):
            raise GenericInferenceError(f"{type_.name} is not a struct type")

        if not declaration.type_parameters:
            return declaration
        if len(declaration.type_parameters) != len(type_.subtypes or []):
            raise GenericInferenceError(
                f"Struct {declaration.name} expects "
                f"{len(declaration.type_parameters)} type argument(s)"
            )

        type_map = dict(zip(declaration.type_parameters, type_.subtypes or []))
        specialized = deepcopy(declaration)
        for field in specialized.fields:
            field.type = self._substitute_type(field.type, type_map)
        return specialized

    def _substitute_type(self, type_: Type, type_map: dict[str, Type]) -> Type:
        mapped = type_map.get(type_.name)
        subtypes = [
            self._substitute_type(subtype, type_map)
            for subtype in (type_.subtypes or [])
        ]

        if mapped is None:
            return Type(name=type_.name, subtypes=subtypes)
        if subtypes:
            return Type(name=mapped.name, subtypes=subtypes)
        return self._without_markers(mapped)

    def _without_markers(self, type_: Type) -> Type:
        return Type(
            name=type_.name,
            subtypes=[
                self._without_markers(subtype)
                for subtype in (type_.subtypes or [])
            ],
        )

    def _struct_field_types(self, name: str) -> dict[str, Type]:
        declaration = self.program.get(name)
        if not isinstance(declaration, StructDecl):
            return {}
        return {field.name: field.type for field in declaration.fields}

    def _format_type(self, type_: Type) -> str:
        prefix = "$" if type_.dollarSign else ""
        if not type_.subtypes:
            return f"{prefix}{type_.name}"
        inner = ", ".join(self._format_type(item) for item in type_.subtypes)
        return f"{prefix}{type_.name}<{inner}>"
