from copy import deepcopy
from ast_nodes import *
from generic_instantiations import FrozenType
from utils.colors import blue, yellow



def look_up_function_var_type(function: FunctionDecl, name: str) -> Type:
    for var in function.parameters:
        if var.name == name:
            return var.type
    for var in function.body.statements:
        if isinstance(var, VarDecl) and var.name == name:
            return var.type
    raise Exception(f"Variable {name} not found")


def get_expression_type(program, scope: FunctionDecl, expr: Expression) -> Type:
    match expr:
        case Identifier():
            if expr.resolved_type is not None:
                return expr.resolved_type
            return look_up_function_var_type(scope, expr.name)
        case IntLiteral():
            return Type(name="int")
        case StringLiteral():
            return Type(name="string")
        case BinaryExpr():
            left_type = get_expression_type(program, scope, expr.left)
            right_type = get_expression_type(program, scope, expr.right)
            assert left_type == right_type, f"Binary expression types must match for operator '{expr.op}': got {left_type} and {right_type}"
            # Comparison operators return bool
            if expr.op in ["<", ">", "<=", ">=", "==", "!="]:
                return Type(name="bool")
            return left_type
        case IfExpr():
            assert expr.else_branch is not None, "If stmt as an expression must have else branch"
            then_type = get_expression_type(program, scope, expr.then_branch)
            else_type = get_expression_type(program, scope, expr.else_branch)
            assert then_type == else_type, f"If expression types must match: then branch is {then_type}, else branch is {else_type}"
            return then_type
        case StructLiteral(type=type_):
            return type_
        case FunctionCall():
            func = program[expr.name]
            assert len(func.type_parameters) == 0, f"Function {expr.name} is a generic function and must be called with type arguments"
            return func.return_type
        case GenericFunctionCall():
            func = program[expr.name]
            type_map = {}
            assert len(func.type_parameters) == len(expr.type_arguments), f"Generic function {expr.name} expects {len(func.type_parameters)} type arguments but got {len(expr.type_arguments)}"
            for i, type_arg in enumerate(expr.type_arguments):
                type_map[func.type_parameters[i]] = type_arg
            return recursively_mapped_type(func.return_type, type_map)
        case FieldAccess():
            type_ = get_expression_type(program, scope, expr.target)
            if type_.name == "Pointer":
                type_ = type_.subtypes[0]
            cls = get_or_make_generic_expanded_struct(program, type_)
            for field in cls.fields:
                if field.name == expr.field:
                    return field.type
            raise Exception(f"Field {expr.field} not found in struct {type_.name}")
        case None:
            return Type(name="void")
        case Block():
            assert isinstance(expr.statements[-1], PassValueFromBlock)
            return get_expression_type(program, scope, expr.statements[-1].value)
        case _:
            raise Exception(f"Unknown expression type: {expr}")



def turn_frozen_type_into_type(frozen_type: FrozenType) -> Type:
    return Type(name=frozen_type.name, subtypes=[turn_frozen_type_into_type(arg) for arg in frozen_type.subtypes])

def recursively_mapped_type(type_: Type | FrozenType, type_map: dict[str, Type]) -> Type:
    if isinstance(type_, Type):
        new_type = deepcopy(type_)
    else:
        new_type = turn_frozen_type_into_type(type_)

    mapped_type = type_map.get(new_type.name)
    mapped_subtypes = [
        recursively_mapped_type(subtype, type_map)
        for subtype in (new_type.subtypes or [])
    ]

    if mapped_type is None:
        return Type(name=new_type.name, subtypes=mapped_subtypes)
    if mapped_subtypes:
        return Type(name=mapped_type.name, subtypes=mapped_subtypes)
    # raise NotImplementedError(f"Type {new_type} not mapped")
    return recursively_mapped_type(mapped_type, {})

generic_expanded_structs: dict[str, Type] = {}


def get_or_make_generic_expanded_struct(program, type_: Type|FrozenType) -> StructDecl:
    if type_.subtypes is None:
        return program[type_.name]
    if f"{type_.name}<{type_.subtypes}>" in generic_expanded_structs:
        return generic_expanded_structs[f"{type_.name}<{type_.subtypes}>"]
    og_struct: StructDecl = program[type_.name]
    assert isinstance(og_struct, StructDecl), f"Type {type_.name} is not a struct"
    type_map = {}
    for i, subtype in enumerate(type_.subtypes):
        type_map[og_struct.type_parameters[i]] = recursively_mapped_type(subtype, type_map)
    expanded_struct: StructDecl = deepcopy(og_struct)
    for field in expanded_struct.fields:
        field.type = recursively_mapped_type(field.type, type_map)
    generic_expanded_structs[f"{type_.name}<{type_.subtypes}>"] = expanded_struct
    return expanded_struct


def type_check_function(program, function: FunctionDecl) -> None:
    for stmt in function.body.statements:
        match stmt:
            case Assignment(target=target, value=value):
                var_type = get_expression_type(program, function, target)
                value_type = get_expression_type(program, function, value)
                assert var_type == value_type, f"Assignment type mismatch in function '{function.name}': variable '{target.name}' has type {var_type} but assigned value has type {value_type}"
                type_check_expression(program, function, value)
            case ReturnStmt(value):
                value_type = get_expression_type(program, function, value)
                if value is not None:
                    assert function.return_type == value_type, f"Return type mismatch in function '{function.name}': expected {function.return_type} but got {value_type}"
                type_check_expression(program, function, value)
            case VarDecl(type=type_, value=value):
                if value is not None:
                    var_type = get_expression_type(program, function, value)
                    assert type_ == var_type, f"Variable declaration type mismatch in function '{function.name}': variable '{stmt.name}' declared as {type_} but initialized with {var_type}"
                type_check_expression(program, function, value)
            case WhileStmt(condition, body):
                cond_type = get_expression_type(program, function, condition)
                assert cond_type == Type(name="bool"), f"While condition in function '{function.name}' must be bool but got {cond_type}"
                # Recursively type check the while loop body
                for inner_stmt in body.statements:
                    match inner_stmt:
                        case Assignment(target=Identifier() as target, value=value):
                            var_type = get_expression_type(
                                program,
                                function,
                                target,
                            )
                            value_type = get_expression_type(program, function, value)
                            assert var_type == value_type, f"Assignment type mismatch in function '{function.name}' (while loop body): variable '{target.name}' has type {var_type} but assigned value has type {value_type}"
                            type_check_expression(program, function, value)
                        case _:
                    
                            pass  # Handle other statement types as needed
            case GenericFunctionCall():
                type_check_expression(program, function, stmt)
            case IfExpr():
                type_check_expression(program, function, stmt.condition)
                type_check_expression(program, function, stmt.then_branch)
                if stmt.else_branch is not None:
                    type_check_expression(program, function, stmt.else_branch)
            case FunctionCall():
                type_check_expression(program, function, stmt)

            case _:
                raise Exception(f"Unknown statement type: {stmt}")



def type_check_struct(program, struct: StructDecl) -> None:
    for field in struct.fields:
        if field.value is not None:
            field_type = get_expression_type(program, struct, field.value)
            assert field.type == field_type, f"Field {struct.name}.{blue(field.name)} type mismatch: expected {field.type} but got {field_type}"



def type_check_expression(program, scope: FunctionDecl, expr: Expression) -> None:
    """
    Recursively type check an expression.
    """
    match expr:
        case Block():
            for statement in expr.statements:
                type_check_expression(program, scope, statement)
        case BinaryExpr():
            type_check_expression(program, scope, expr.left)
            type_check_expression(program, scope, expr.right)
            left_type = get_expression_type(program, scope, expr.left)
            right_type = get_expression_type(program, scope, expr.right)
            assert left_type == right_type, f"Binary expression type mismatch: left is {left_type}, right is {right_type}"
        case FunctionCall():
            func: FunctionDecl = program[expr.name]
            assert len(func.type_parameters) == 0, f"Function {expr.name} is a generic function and must be called with type arguments"
            assert len(expr.arguments) == len(func.parameters), f"Function {expr.name} called with wrong number of arguments"
            for arg in expr.arguments:
                param = func.parameters[expr.arguments.index(arg)]
                type_check_expression(program, scope, arg)
                arg_type = get_expression_type(program, scope, arg)
                param_type = param.type
                assert arg_type == param_type, f"Function {expr.name} argument {yellow(param.name)} called with wrong argument type: expected {param_type} but got {arg_type} in function {yellow(scope.name)}"
        case StructLiteral():
            structDecl = program[expr.type.name]
            seen_fields = set()
            for fieldAssignment in expr.fields:
                field = structDecl.get_field(fieldAssignment.name)
                fieldAssignmentType = get_expression_type(program, scope, fieldAssignment.value)
                assert fieldAssignmentType == field.type, f"Field {structDecl.name}.{blue(fieldAssignment.name)} type mismatch: expected {field.type} but got {fieldAssignmentType}"
                seen_fields.add(field.name)
                type_check_expression(program, scope, fieldAssignment.value)
            for field in structDecl.fields:
                if field.name not in seen_fields and field.value is None:
                    raise Exception(f"Field {structDecl.name}.{blue(field.name)} not found in struct literal")
                
        case StructDecl():
            for field in expr.fields:
                field_type = get_expression_type(program, scope, field)
                if field_type is not None:
                    type_check_expression(program, scope, field)
                
        case IfExpr():
            type_check_expression(program, scope, expr.condition)
            type_check_expression(program, scope, expr.then_branch)
            type_check_expression(program, scope, expr.else_branch)
            then_type = get_expression_type(program, scope, expr.then_branch)
            else_type = get_expression_type(program, scope, expr.else_branch)
            assert then_type == else_type, f"If expression type mismatch: then branch is {then_type}, else branch is {else_type}"
        case GenericFunctionCall():
            func = program[expr.name]
            type_map = {}
            for i, type_arg in enumerate(expr.type_arguments):
                type_map[func.type_parameters[i]] = type_arg
            for i, arg in enumerate(expr.arguments):
                param = func.parameters[i]
                type_check_expression(program, scope, arg)
                arg_type = get_expression_type(program, scope, arg)
                assert arg_type == recursively_mapped_type(param.type, type_map), f"Generic function {expr.name} argument {i} called with wrong argument type: expected {recursively_mapped_type(param.type, type_map)} but got {arg_type}"
        # case _:
        #     raise Exception(f"Unknown expression type: {expr}")



def type_check_program(program: dict[str, FunctionDecl | StructDecl]):
    for name, decl in program.items():
        match decl:
            case FunctionDecl():
                type_check_function(program, decl)
            case StructDecl():
                type_check_struct(program, decl)
            case _:
                raise Exception(f"Unknown declaration type: {decl}")
