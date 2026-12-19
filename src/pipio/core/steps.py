from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Callable, Any, Literal, TypeAlias
from uuid import UUID

from pipio.core.expressions import Expression, Ref
from pipio.core.ir import Value, Binding, Bindings, ErrorSpec


@dataclass(frozen=True, slots=True, eq=False)
class Step:
    """Represent a pipeline step"""

    id: UUID = field(default_factory=uuid.uuid4, repr=False, kw_only=True)


@dataclass(frozen=True, slots=True, eq=False)
class Call(Step):
    """Represent a function call, optionally with arguemnts"""
    fn: Callable[..., Any]
    kwargs: CallKwargs = ()


CallArgument: TypeAlias = Expression | Value
CallKwargs: TypeAlias = tuple[Binding[CallArgument], ...]


@dataclass(frozen=True, slots=True, eq=False)
class Let(Step):
    """
    Represent the let primitive, which allows the binding of values to names.
    """
    bindings: LetBindings


@dataclass(frozen=True, slots=True, eq=False)
class Transform(Step):
    """
    Represent the transform primitive, which allows threading a source trough an
    ordered chain.
    """
    source: TransformSource
    steps: TransformChain


@dataclass(frozen=True, slots=True)
class State:
    """
    Declare a state store, stored as a let binding value.
    A run-state declaration literal, stored as a let binding value.

    Neither a Step nor an Expression; validate() enforces that it
    appears only as a root-pipeline let binding value.
    """
    initial: Any = None


BindableValue: TypeAlias = Call | Transform | Expression | Value | State
LetBindings: TypeAlias = tuple[Binding[BindableValue], ...]


@dataclass(frozen=True, slots=True, eq=False)
class Break(Step):
    pass
    """Represent the break_ primitive."""


@dataclass(frozen=True, slots=True, eq=False)
class Log(Step):
    """Represent the log primitive."""
    level: Literal["info", "warning", "error"]
    template: str


@dataclass(frozen=True, slots=True, eq=False)
class Throw(Step):
    """Represent the throw primitive."""
    error: ErrorSpec


@dataclass(frozen=True, slots=True, eq=False)
class Label(Step):
    """
    Label a (sub)pipeline so that it can be referred to later, for instance
    using a RunSummary.done reader.
    """
    label: str
    body: Pipeline


@dataclass(frozen=True, eq=False)
class Mutate(Step):
    """Represent the mutate primitive"""
    target: Ref
    next_value: Any


type Pipeline = list[Step] | tuple[Step]
