from dataclasses import dataclass
from enum import Enum


class Operator(Enum):
    APPEND = 1
    MUL = 2
    DIV = 3
    REPLACE = 4
    OCT = 5
    BKSP = 6


@dataclass
class Operation:
    operator: Operator
    lhs: str | None = None
    rhs: str | None = None

    def __str__(self):
        match self.operator:
            case Operator.APPEND:
                return f"[{self.lhs}]"
            case Operator.MUL:
                return f"[*{self.lhs}]"
            case Operator.DIV:
                return f"[/{self.lhs}]"
            case Operator.REPLACE:
                return f"[{self.lhs}->{self.rhs}]"
            case Operator.OCT:
                return "[oct]"
            case Operator.BKSP:
                return "[bksp]"

    __repr__ = __str__


class Factory:
    ops: list[Operation]

    def __init__(self, settings: list[str]):
        self.ops = self.parse(settings)

    def parse(self, settings) -> list[Operation]:
        def parse_internal(op):
            match op:
                case "oct":
                    return Operation(Operator.OCT)
                case "bksp":
                    return Operation(Operator.BKSP)
                case _ if "->" in op:
                    a, b = op.split("->")
                    return Operation(Operator.REPLACE, a, b)
                case _ if op[0] == "*":
                    return Operation(Operator.MUL, op[1:])
                case _ if op[0] == "/":
                    return Operation(Operator.DIV, op[1:])
                case _:
                    return Operation(Operator.APPEND, op)

        return [parse_internal(op) for op in settings]

    def compute(self, value: int, operation: Operation) -> int:
        match operation.operator:
            case Operator.APPEND:
                return int(str(value) + operation.lhs)
            case Operator.MUL:
                return value * int(operation.lhs)
            case Operator.DIV:
                return value // int(operation.lhs)
            case Operator.REPLACE:
                old, new = operation.lhs, operation.rhs
                return int(str(value).replace(old, new))
            case Operator.BKSP:
                return value // 10
            case Operator.OCT:
                return int(f"{value:o}")

        