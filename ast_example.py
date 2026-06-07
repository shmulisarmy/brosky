from colors import blue
from colors import yellow
from ast_nodes import *
# sys.path.insert(0, '/Users/shmuli/all-compilers/brosky')

# AST representation of main.code

program = {
    "Person": StructDecl(
        name="Person",
        fields=[
            VarDecl(name="name", type=Type(name="string"), value=None),
            VarDecl(name="age", type=Type(name="int"), value=IntLiteral(value=42))
        ]
    ),

    "add": FunctionDecl(
        name="add",
        return_type=Type(name="int"),
        parameters=[
            VarDecl(name="a", type=Type(name="int"), value=None),
            VarDecl(name="b", type=Type(name="int"), value=None)
        ],
        body=Block(statements=[
            ReturnStmt(
                value=BinaryExpr(
                    left=Identifier(name="a"),
                    op="+",
                    right=Identifier(name="b")
                )
            )
        ])
    ),
    "generic_add": FunctionDecl(
        name="generic_add",
        return_type=Type(name="T"),
        type_parameters=[
            TypeParam("T")
        ],
        parameters=[
            VarDecl(name="a", type=Type(name="T"), value=None),
            VarDecl(name="b", type=Type(name="T"), value=None)
        ],
        body=Block(statements=[
            VarDecl(name="result", type=Type(name="T"), value=None),
            Assignment(target=Identifier(name="result"), value=BinaryExpr(
                left=Identifier(name="a"),
                op="+",
                right=Identifier(name="b")
            )),
            ReturnStmt(
                value=Identifier(name="result")
            )
        ])
    ),  
    "main": FunctionDecl(
        name="main",
        return_type=Type(name="void"),
        body=Block(statements=[
            VarDecl(
                name="person",
                type=Type(name="Person"),
                value=StructLiteral(
                    type=Type(name="Person"),
                    fields=[
                        FieldAssignment(
                            name="name",
                            value=StringLiteral(value="John")
                        ),
                        FieldAssignment(
                            name="age",
                            value=IntLiteral(value=30)
                        )
                    ]
                )
            ),
            VarDecl(
                name="a",
                type=Type(name="int"),
                value=IntLiteral(value=5)
            ),
            VarDecl(
                name="b",
                type=Type(name="int"),
                value=IntLiteral(value=10)
            ),
            VarDecl(
                name="c",
                type=Type(name="int"),
                value=IntLiteral(value=15)
            ),
            VarDecl(
                name="d",
                type=Type(name="int"),
                value=IntLiteral(value=20)
            ),
            VarDecl(
                name="e",
                type=Type(name="int"),
                value=FunctionCall(
                    name="add",
                    arguments=[
                        Identifier(name="a"),
                        Identifier(name="d")
                    ]
                )
            ),
            VarDecl(
                name="f",
                type=Type(name="int"),
                value=GenericFunctionCall(
                    name="generic_add",
                    type_arguments=[
                        Type(name="int")
                    ],
                    arguments=[
                        Identifier(name="a"),
                        Identifier(name="d")
                    ]
                )
            ),
            Assignment(
                target=Identifier(name="e"),
                    value=FunctionCall(
                        name="add",
                        arguments=[
                            Identifier(name="a"),
                            Identifier(name="d")
                        ]
                    )
            ),
            Assignment(
                target=Identifier(name="f"),
                value=GenericFunctionCall(
                    name="generic_add",
                    type_arguments=[
                        Type(name="int")
                    ],
                    arguments=[
                        Identifier(name="a"),
                        Identifier(name="d")
                    ]
                )
            ),
            WhileStmt(
                condition=BinaryExpr(
                    left=Identifier(name="a"),
                    op="<",
                    right=Identifier(name="b")
                ),
                body=Block(statements=[
                    Assignment(
                        target=Identifier(name="a"),
                        value=BinaryExpr(
                            left=Identifier(name="a"),
                            op="+",
                            right=IntLiteral(value=1)
                        )
                    )
                ])
            ),
            Assignment(
                target=Identifier(name="a"),
                value=BinaryExpr(
                    left=Identifier(name="c"),
                    op="+",
                    right=Identifier(name="d")
                )
            ),
            Assignment(
                target=Identifier(name="a"),
                value=IfExpr(
                    condition=BinaryExpr(
                        left=Identifier(name="a"),
                        op=">",
                        right=Identifier(name="b")
                    ),
                    then_branch=Identifier(name="c"),
                    else_branch=Identifier(name="d")
                )
            )
        ])
    )
}

