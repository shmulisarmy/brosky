from __future__ import annotations
from utils.colors import green

from collections import deque
from dataclasses import dataclass

from ast_nodes import (
    Assignment,
    BinaryExpr,
    Block,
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


@dataclass(frozen=True, order=True)
class FrozenType:
    name: str
    subtypes: tuple["FrozenType", ...] = ()



    def __str__(self):
        sub_str = ""
        if self.subtypes:
            sub_str = f"<{', '.join(str(t) for t in self.subtypes)}>"
        return f"{green(self.name)}{sub_str}"


@dataclass(frozen=True, order=True)
class FunctionInstance:
    name: str
    type_arguments: tuple[FrozenType, ...] = ()


@dataclass(frozen=True)
class GenericCallEdge:
    caller: FunctionInstance
    callee: FunctionInstance


@dataclass
class GenericInstantiationReport:
    instantiations: dict[str, set[tuple[FrozenType, ...]]]
    edges: list[GenericCallEdge]
    warnings: list[str]

    def formatted_lines(self) -> list[str]:
        lines: list[str] = []
        for function_name in sorted(self.instantiations):
            type_argument_sets = sorted(self.instantiations[function_name])
            if not type_argument_sets:
                lines.append(f"{function_name}: <not called>")
                continue
            lines.append(f"{function_name}:")
            for type_arguments in type_argument_sets:
                lines.append(f"  - {FunctionInstance(function_name, type_arguments)}")
        if self.warnings:
            lines.append("warnings:")
            lines.extend(f"  - {warning}" for warning in self.warnings)
        return lines


def collect_generic_instantiations(
    program: dict[str, StructDecl | FunctionDecl],
    entrypoints: list[str] | None = None,
    max_type_depth: int = 32,
) -> GenericInstantiationReport:
    """
    Find concrete generic function instantiations reachable from non-generic code.

    The analysis is a fixed-point walk over function instances. Generic bodies are
    visited after substituting that instance's type arguments, so recursive calls
    terminate when they rediscover an already-seen concrete instance.
    """
    generic_names = {
        name
        for name, decl in program.items()
        if isinstance(decl, FunctionDecl) and decl.type_parameters
    }
    instantiations: dict[str, set[tuple[FrozenType, ...]]] = {
        name: set()
        for name in generic_names
    }
    edges: list[GenericCallEdge] = []
    warnings: list[str] = []
    queued: set[FunctionInstance] = set()
    processed: set[FunctionInstance] = set()
    worklist: deque[FunctionInstance] = deque()

    root_names = entrypoints
    if root_names is None:
        root_names = [
            name
            for name, decl in program.items()
            if isinstance(decl, FunctionDecl) and not decl.type_parameters
        ]

    def enqueue(instance: FunctionInstance) -> None:
        if instance in queued or instance in processed:
            return
        queued.add(instance)
        worklist.append(instance)

    for name in root_names:
        decl = program.get(name)
        if isinstance(decl, FunctionDecl):
            enqueue(FunctionInstance(name=name))

    while worklist:
        instance = worklist.popleft()
        queued.discard(instance)
        if instance in processed:
            continue
        processed.add(instance)

        function = program.get(instance.name)
        if not isinstance(function, FunctionDecl):
            continue

        type_map = {
            type_parameter: type_argument
            for type_parameter, type_argument in zip(function.type_parameters, instance.type_arguments)
        }

        for call in _iter_calls_in_block(function.body):
            for argument in call.arguments:
                _enqueue_regular_function_calls(argument, program, enqueue)

            if isinstance(call, FunctionCall):
                callee = program.get(call.name)
                if isinstance(callee, FunctionDecl) and not callee.type_parameters:
                    enqueue(FunctionInstance(name=callee.name))
                continue

            callee = program.get(call.name)
            if not isinstance(callee, FunctionDecl):
                continue
            if not callee.type_parameters:
                enqueue(FunctionInstance(name=callee.name))
                continue

            type_arguments = tuple(
                _substitute_type(_freeze_type(type_argument), type_map)
                for type_argument in call.type_arguments
            )
            callee_instance = FunctionInstance(name=call.name, type_arguments=type_arguments)
            edges.append(GenericCallEdge(caller=instance, callee=callee_instance))
            instantiations[call.name].add(type_arguments)

            if _max_depth(type_arguments) > max_type_depth:
                warnings.append(
                    f"stopped expanding {format_function_instance(callee_instance)} because its type depth exceeded {max_type_depth}"
                )
                continue

            enqueue(callee_instance)

    return GenericInstantiationReport(
        instantiations=instantiations,
        edges=edges,
        warnings=warnings,
    )


def format_function_instance(instance: FunctionInstance) -> str:
    if not instance.type_arguments:
        return instance.name
    return f"{instance.name}<{', '.join(format_type(type_) for type_ in instance.type_arguments)}>"


def format_type(type_: FrozenType) -> str:
    if not type_.subtypes:
        return type_.name
    return f"{type_.name}<{', '.join(format_type(subtype) for subtype in type_.subtypes)}>"


def _iter_calls_in_block(block: Block):
    for statement in block.statements:
        yield from _iter_calls_in_statement(statement)


def _iter_calls_in_statement(statement):
    if isinstance(statement, VarDecl):
        yield from _iter_calls_in_expression(statement.value)
        return

    if isinstance(statement, Assignment):
        yield from _iter_calls_in_expression(statement.value)
        return

    if isinstance(statement, ReturnStmt):
        yield from _iter_calls_in_expression(statement.value)
        return

    if isinstance(statement, WhileStmt):
        yield from _iter_calls_in_expression(statement.condition)
        yield from _iter_calls_in_block(statement.body)
        return

    yield from _iter_calls_in_expression(statement)


def _iter_calls_in_expression(expr):
    if expr is None:
        return

    if isinstance(expr, (FunctionCall, GenericFunctionCall)):
        yield expr
        for argument in expr.arguments:
            yield from _iter_calls_in_expression(argument)
        return

    if isinstance(expr, BinaryExpr):
        yield from _iter_calls_in_expression(expr.left)
        yield from _iter_calls_in_expression(expr.right)
        return

    if isinstance(expr, IfExpr):
        yield from _iter_calls_in_expression(expr.condition)
        yield from _iter_calls_in_expression(expr.then_branch)
        yield from _iter_calls_in_expression(expr.else_branch)
        return

    if isinstance(expr, StructLiteral):
        for field in expr.fields:
            yield from _iter_calls_in_expression(field.value)
        return

    if isinstance(expr, Assignment):
        yield from _iter_calls_in_expression(expr.value)
        return

    if isinstance(expr, (Identifier, IntLiteral, StringLiteral)):
        return


def _enqueue_regular_function_calls(expr, program, enqueue) -> None:
    for call in _iter_calls_in_expression(expr):
        if not isinstance(call, FunctionCall):
            continue
        callee = program.get(call.name)
        if isinstance(callee, FunctionDecl) and not callee.type_parameters:
            enqueue(FunctionInstance(name=callee.name))


def _freeze_type(type_: Type) -> FrozenType:
    return FrozenType(
        name=type_.name,
        subtypes=tuple(_freeze_type(subtype) for subtype in (type_.subtypes or [])),
    )


def _substitute_type(type_: FrozenType, type_map: dict[str, FrozenType]) -> FrozenType:
    mapped_type = type_map.get(type_.name)
    if mapped_type is not None and not type_.subtypes:
        return mapped_type
    if not type_.subtypes:
        return type_
    return FrozenType(
        name=type_.name,
        subtypes=tuple(_substitute_type(subtype, type_map) for subtype in type_.subtypes),
    )


def _max_depth(type_arguments: tuple[FrozenType, ...]) -> int:
    if not type_arguments:
        return 0
    return max(_type_depth(type_argument) for type_argument in type_arguments)


def _type_depth(type_: FrozenType) -> int:
    if not type_.subtypes:
        return 1
    return 1 + max(_type_depth(subtype) for subtype in type_.subtypes)


def main() -> None:
    import sys

    from brosky_parser import parse_file

    path = sys.argv[1] if len(sys.argv) > 1 else "main.code"
    report = collect_generic_instantiations(parse_file(path))
    for line in report.formatted_lines():
        print(line)


if __name__ == "__main__":
    main()
