from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Generic, TypeAlias, TypeVar


BindingValueT = TypeVar("BindingValueT")


@dataclass(frozen=True, slots=True)
class Value:
    """Represent a literal value embedded in the IR."""
    value: Any


@dataclass(frozen=True, slots=True)
class Binding(Generic[BindingValueT]):
    """Represent a binding of a name to something else."""
    name: str
    value: BindingValueT


Bindings: TypeAlias = tuple[Binding[Any], ...]


@dataclass(frozen=True, slots=True)
class ErrorSpec:
    """Represents error data used by Throw and Attempt."""
    exc_type: type[BaseException]
    template: str | None = None
