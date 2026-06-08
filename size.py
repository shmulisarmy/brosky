from ast_nodes import Type
def size_of(program, type: Type):
    match type.name:
        case "int":
            return 1
        case "string":
            return 3
        case _:
            cls = program[type.name]
            return sum(size_of(program, field.type) for field in cls.fields)



def field_offset(program, type: Type, field_name: str):
    cls = program[type.name]
    offset = 0
    for field in cls.fields:
        if field.name == field_name:
            return offset
        offset += size_of(program, field.type)
    raise Exception(f"Field {field_name} not found in {type.name}")
