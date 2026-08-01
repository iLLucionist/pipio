from __future__ import annotations

from dataclasses import dataclass
from typing import TypeAlias

from pipio.core.expressions import Expression
from pipio.core.ir import Value


Operand: TypeAlias = Expression | Value


@dataclass(frozen=True, slots=True, eq=False)
class BinaryPredicateExpression(Expression):
    left: Operand
    right: Operand


@dataclass(frozen=True, slots=True, eq=False)
class UnaryPredicateExpression(Expression):
    operand: Operand


@dataclass(frozen=True, slots=True, eq=False)
class Equals(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class NotEquals(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class LessThan(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class LessThanOrEqual(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class GreaterThan(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class GreaterThanOrEqual(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class And(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class Or(BinaryPredicateExpression):
    pass


@dataclass(frozen=True, slots=True, eq=False)
class Not(UnaryPredicateExpression):
    pass
