from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from ir_nodes import (
    AddOffset,
    BinaryOperation,
    CallFunction3,
    ExtendStackBy,
    IRInstruction3,
    Jump,
    JumpIfZero,
    Label,
    LoadAddressedValue2,
    LoadFieldAddress2,
    LoadIntLiteral,
    LoadLocalAddress2,
    LoadStringLiteral,
    ReturnValue2,
    SaveStackLocation,
    StoreAddressedValue,
    StoreLocal2,
)

