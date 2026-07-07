from type_compiler import get_or_make_generic_expanded_struct, type_check_program
from size import field_offset
from ir_nodes import CallGenericFunction
from ir_nodes import ReturnValue1
from type_compiler import recursively_mapped_type
from generic_instantiations import FrozenType
from size import size_of
from copy import deepcopy
from collections import defaultdict
from brosky_parser import parse_file
from generate_ir import generate_program_ir
from generic_instantiations import collect_generic_instantiations
from ast_nodes import FunctionDecl, StructDecl
from ir_nodes import *
from generic_instantiations import GenericInstantiationReport
from vm import StackFrame, VirtualMachine
from generic_resolver import _GenericResolver

program = parse_file("main.code")
_GenericResolver(program).resolve()
type_check_program(program)



print("Generic function instantiations:")
program_copy = deepcopy(program)
instantiations = collect_generic_instantiations(program)
program_was_not_changed = program == program_copy
assert program_was_not_changed, "Program changed during generic instantiation"


def format_generic_function_name(name: str, type_arguments: tuple[Type, ...]) -> str:
    return f"{name}<{','.join(str(t) for t in type_arguments)}>"


ir1 = generate_program_ir(program).functions

def ir_1_to_ir_2(program: dict[str, FunctionDecl | StructDecl]) -> dict[str, list[IRInstruction2]]:
    instructions_by_function: dict[str, list[IRInstruction2]] = {}
    for function in ir1:
        for instantiation in instantiations.instantiations.get(function.name, [()]):
            instructions = []
            instantiation: set[tuple[FrozenType]]
            #
            type_map = {}
            for i, concrete_type in enumerate(instantiation):
                type_map[program[function.name].type_parameters[i]] = concrete_type
            #
            var_offsets: dict[str, tuple[int, int]] = {}
            offset_upto = 0
            instruction_set = list(deepcopy(function.instructions))

            for param in function.parameters:
                type_= recursively_mapped_type(param.type, type_map)
                print(f"{type_=}")
                var_offsets[param.name] = (offset_upto, size_of(program, type_))
                offset_upto += var_offsets[param.name][1]
            for i, instruction in enumerate(instruction_set):
                instruction: IRInstruction1
                match instruction:
                    case DeclareLocalNamed(name, type_):
                        var_offsets[name] = (offset_upto, size_of(program, recursively_mapped_type(type_, type_map)))
                        instruction_set[i] = ExtendStackBy(var_offsets[name][1])
                        offset_upto += var_offsets[name][1]
                    case LoadIntLiteral(value):
                        pass
                    case LoadStringLiteral(value):
                        pass
                    case LoadAddressedValue(type=type_):
                        mapped_type = recursively_mapped_type(type_, type_map)
                        instruction_set[i] = LoadAddressedValue2(size_of(program, mapped_type))
                    case LoadLocalAddress(name):
                        offset, size = var_offsets[name]
                        instruction_set[i] = LoadLocalAddress2(offset)
                    case LoadFieldAddress1(struct_type, field_name):
                        cls = get_or_make_generic_expanded_struct(program, recursively_mapped_type(struct_type, type_map))
                        print(f"{cls=}")
                        # field_type = cls.get_field(field_name).type
                        # field_size = size_of(program, recursively_mapped_type(field_type, type_map))
                        instruction_set[i] = LoadFieldAddress2(field_offset=field_offset(program, cls, field_name))
                    case StoreLocal(name):
                        offset, size = var_offsets[name]
                        instruction_set[i] = StoreLocal2(offset, size)
                    
                    case ReturnValue1(value_type):
                        mapped_type = recursively_mapped_type(value_type, type_map)
                        instruction_set[i] = ReturnValue2(size_of(program, mapped_type))
                    case BinaryOperation(operator, left_type, right_type, result_type):
                        # TODO: Replace generic type placeholders with concrete types
                        pass
                    case CallGenericFunction(name, type_arguments):
                        mapped_type_arguments = tuple(map(lambda t: recursively_mapped_type(t, type_map), type_arguments))
                        instruction_set[i] = CallGenericFunction(name, mapped_type_arguments)
                    case StoreAddressedValue(type=type_):
                        mapped_type = recursively_mapped_type(type_, type_map)
                        instruction_set[i] = StoreAddressedValue2(size_of(program, mapped_type))
                    case _:
                        assert isinstance(instruction, (
                            ReturnValue1,
                            LoadAddressedValue,
                            AddOffset,
                            SaveStackLocation,
                            JumpIfZero,
                            Jump,
                            CallFunction,
                            Label,
                            CallBuiltinFunction
                            
                        )), f"Unexpected instruction type: {type(instruction)}"
                        print(f'{instruction}')
            if format_generic_function_name(function.name, instantiation) in instructions_by_function:
                print("\nduplicate function found!")
                raise Exception(f"Function {function.name} with instantiation {instantiation} already exists")
            instructions_by_function[format_generic_function_name(function.name, instantiation)] = instruction_set
    return instructions_by_function


instructions_by_function = ir_1_to_ir_2(program)




def flatten_instruction_set(instructions_by_function: dict[str, list[IRInstruction2]]):
    function_start_instruction_addresses = {}
    function_start_instruction_addresses_reverse_map = {}
    global_instruction_set = []
    for key, value in instructions_by_function.items():
        function_start_instruction_addresses[key] = len(global_instruction_set)
        function_start_instruction_addresses_reverse_map[len(global_instruction_set)] = key
        for instruction in value:
            global_instruction_set.append(instruction)
    return function_start_instruction_addresses, function_start_instruction_addresses_reverse_map, global_instruction_set
        
    
function_start_instruction_addresses, function_start_instruction_addresses_reverse_map, global_instruction_set = flatten_instruction_set(instructions_by_function)
print(f'{list(function_start_instruction_addresses.keys()) = }')
print(f'function_start_instruction_addresses')
for key in function_start_instruction_addresses.keys():
    print(f'\n{key}')


# ir stage 2 to stage 3
def ir_2_to_ir_3(instructions: list[IRInstruction2]) -> list[IRInstruction3]:
    """now that the instruction set has been flattened, we now know the function start addresses of a given function that we are trying to call"""
    instructions = deepcopy(instructions)
    for i, instruction in enumerate(instructions):
        match instruction:
            case CallFunction(name):
                instructions[i] = CallFunction3(function_start_instruction_addresses[f"{name}<>"])
            case CallGenericFunction(name, type_arguments):
                print(f'{i = }')
                instructions[i] = CallFunction3(function_start_instruction_addresses[format_generic_function_name(name, type_arguments)])
    return instructions

global_instruction_set = ir_2_to_ir_3(global_instruction_set)

def display_instructions(instructions: list[IRInstruction3]):
    for i, instruction in enumerate(instructions):
        if i in function_start_instruction_addresses_reverse_map:
            print(f"\n{function_start_instruction_addresses_reverse_map[i]} ({i})")
        print(f"\t{instruction}")




display_instructions(global_instruction_set)
vm = VirtualMachine(global_instruction_set, function_start_instruction_addresses["main<>"])
vm.frames.append(StackFrame(base=0, return_address=None))
vm.run(program)

# display_instructions(global_instruction_set)
