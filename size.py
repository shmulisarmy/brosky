from ast_nodes import StructDecl, Type
from generic_instantiations import FrozenType
from type_compiler import get_or_make_generic_expanded_struct
from typeguard import typechecked
from utils.decorators import log, log_with_out_first_arg

# @log_with_out_first_arg
def size_of(program, type: Type|FrozenType)-> int:
    match type.name:
        case "int":
            return 1
        case "Pointer":
            return 1
        case "void":
            return 0
        case "string":
            return 3
        case _:
            cls = get_or_make_generic_expanded_struct(program, type)
            return sum(size_of(program, field.type) for field in cls.fields)


@log_with_out_first_arg
def field_offset(program, cls: StructDecl, field_name: str) -> int:
    # cls = get_or_make_generic_expanded_struct(program, type)
    offset = 0
    for field in sorted(cls.fields, key=lambda field: field.name):
        if field.name == field_name:
            return offset
        offset += size_of(program, field.type)
    raise Exception(f"Field {field_name} not found in {type.name}")
