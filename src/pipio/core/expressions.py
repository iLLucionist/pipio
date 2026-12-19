from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Any, Callable, TYPE_CHECKING, TypeAlias, TypeVar

from pipio.core.ir import Value


if TYPE_CHECKING:
    from pipio.core.steps import Call, Mutate


def _operand(value: Any) -> Expression | Value:
    """Make sure to wrap Python literals in Value()"""
    if isinstance(value, (Expression, Value)):
        return value
    return Value(value)


# Preserve the concrete PathExpression subtype across generic operations.
PathExpressionT = TypeVar("PathExpressionT", bound="PathExpression")


def _append_path(
    expression: PathExpressionT,
    segment: PathSegment
) -> PathExpressionT:
    """Extend path and return new immutable PathExpression dataclass"""
    return replace(
        expression,
        _path=(*expression._path, segment)
    )


class Expression:
    """A symbolic value evaluated later against pipeline context."""
    __slots__ = ()

    def __eq__(self, other):  #pyright: ignore[reportIncompatibleMethodOverride]
        from pipio.core.predicates import Equals
        return Equals(self, _operand(other))

    def __ne__(self, other):  #pyright: ignore[reportIncompatibleMethodOverride]
        from pipio.core.predicates import NotEquals
        return NotEquals(self, _operand(other))

    def __lt__(self, other):
        from pipio.core.predicates import LessThan
        return LessThan(self, _operand(other))

    def __le__(self, other):
        from pipio.core.predicates import LessThanOrEqual
        return LessThanOrEqual(self, _operand(other))

    def __gt__(self, other):
        from pipio.core.predicates import GreaterThan
        return GreaterThan(self, _operand(other))

    def __ge__(self, other):
        from pipio.core.predicates import GreaterThanOrEqual
        return GreaterThanOrEqual(self, _operand(other))

    def __and__(self, other):
        from pipio.core.predicates import And
        return And(self, _operand(other))

    def __or__(self, other):
        from pipio.core.predicates import Or
        return Or(self, _operand(other))

    def __invert__(self):
        from pipio.core.predicates import Not
        return Not(self)

    def __bool__(self):
        raise TypeError(
            "A pipio expression was used as a Python boolean. "
            "Use '&' and '|' instead of 'and' and 'or'; "
            "use '~' instead of 'not'."
        )



@dataclass(frozen=True, slots=True)
class Attr:
    """Represent attribute lookup path segment: ref('x').display_name"""
    _name: str


@dataclass(frozen=True, slots=True)
class Key:
    """Represent index-based lookup path segment: ref('x')[0]"""
    _key: Expression | Value


PathSegment: TypeAlias = Attr | Key
Path: TypeAlias = tuple[PathSegment, ...]


@dataclass(frozen=True, slots=True, eq=False)
class PathExpression(Expression):
    """Represents attribute/key access on object, such as ref"""

    _path: Path = field(default=(), kw_only=True)

    def __getattr__(self: PathExpressionT, name: str) -> PathExpressionT:
        # Protect private
        if name.startswith("_"):
            raise AttributeError(name)

        return _append_path(
            self,
            Attr(name),
        )


    def __getitem__(self: PathExpressionT, key: object) -> PathExpressionT:
        return _append_path(
            self,
            Key(_operand(key)),
        )


@dataclass(frozen=True, slots=True, eq=False)
class Ref(PathExpression):
    """Represent reference to a variable"""
    _name: str

    def set(self, operation: Callable[..., Any] | Call) -> Mutate:
        """
        Construct a mutate primitive to represent the intent to change the
        value held under the ref.
        """
        from pipio.core.primitives import mutate

        return mutate(self, operation)


@dataclass(frozen=True, slots=True, eq=False)
class Item(PathExpression):
    """Read the current item in the innermost Each."""
    pass


@dataclass(frozen=True, slots=True, eq=False)
class Index(PathExpression):
    """Read the current zero-based iteration index."""
    pass
