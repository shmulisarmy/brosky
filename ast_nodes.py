from typing import TypeAlias
from dataclasses import field
from dataclasses import dataclass
from typing import List
from utils.colors import green

@dataclass
class Identifier:
    name: str
    resolved_type: 'Type | None' = field(
        default=None,
        compare=False,
        repr=False,
    )
    
@dataclass
class StringLiteral:
    value: str  

@dataclass
class IntLiteral:
    value: int

@dataclass
class BinaryExpr:
    left: 'Expression'
    op: str
    right: 'Expression'

@dataclass
class IfExpr:
    condition: 'Expression'
    then_branch: 'Expression'
    else_branch: 'Expression'


@dataclass
class PassValueFromBlock:
    value: 'Expression'
@dataclass
class FieldAccess:
    target: 'Expression'
    field: str

@dataclass
class Assignment:
    target: Expression
    value: 'Expression'


@dataclass
class StructDecl:
    name: str
    fields: List[VarDecl]
    methods: List[FunctionDecl]
    type_parameters: List[str]


    def get_field(self, name: str) -> VarDecl:
        for field in self.fields:
            if field.name == name:
                return field
        raise Exception(f"Field {name} not found in struct {self.name}")




@dataclass
class FieldAssignment:
    name: str
    value: 'Expression'



@dataclass
class Type:
    name: str
    subtypes: List['Type'] = field(default_factory=list)
    dollarSign: bool = False


    def __str__(self):
        sub_str = ""
        if self.subtypes:
            sub_str = f"<{', '.join(str(t) for t in self.subtypes)}>"
        return f"{green(self.name)}{sub_str}"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Type):
            raise TypeError(f"Cannot compare Type with {type(other)}")
        if self.name != other.name:
            return False

        this_subtypes_count = len(self.subtypes) if self.subtypes else 0
        other_subtypes_count = len(other.subtypes) if other.subtypes else 0


        if this_subtypes_count != other_subtypes_count:
            return False
        if this_subtypes_count == 0:
            return True
        for subtype, other_subtype in zip(self.subtypes, other.subtypes):
            if subtype != other_subtype:
                return False
        return True

@dataclass
class StructLiteral:
    type: Type
    fields: List[FieldAssignment]

@dataclass
class VarDecl:
    name: str
    type: Type
    value: 'Expression'

@dataclass
class Block:
    statements: List['Statement']

@dataclass
class WhileStmt:
    condition: 'Expression'
    body: Block

@dataclass
class FunctionCall:
    name: str
    arguments: List['Expression']


@dataclass
class GenericFunctionCall:
    name: str
    arguments: List['Expression']
    type_arguments: List[Type]
    
@dataclass
class ReturnStmt:
    value: 'Expression'
TypeParam: TypeAlias = str
@dataclass
class FunctionDecl:
    name: str
    body: Block
    return_type: Type
    parameters: List[VarDecl] = field(default_factory=list)
    type_parameters: List[TypeParam] = field(default_factory=list)
    dollar_sign_paths: list[list[int]] | None = None
Expression = Identifier | IntLiteral | StringLiteral | BinaryExpr | IfExpr | FieldAccess | StructLiteral | Assignment | FunctionCall | GenericFunctionCall | Block
Statement = VarDecl | WhileStmt | Assignment | PassValueFromBlock | Expression | ReturnStmt
TopLevelDecl = StructDecl | FunctionDecl
