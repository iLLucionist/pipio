from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from pipio.fault import Continue, Halt
from pipio.nodes.ref import Ref, StateRead


@dataclass(frozen=True)
class Binding:
    """Bind a function's result to a name."""

    name: str
    fn: Any


@dataclass(frozen=True)
class BindingBlock:
    """Several bindings, kept in order."""

    bindings: tuple[Binding, ...]


@dataclass(frozen=True)
class SideEffect:
    """Run a function and keep no value."""

    fn: Any


@dataclass(frozen=True)
class Mutate:
    """Write into an existing bound object."""

    target: Ref
    fn: Any


@dataclass(frozen=True)
class Each:
    """Run a block once per item in a collection."""

    source: Any
    steps: tuple


@dataclass(frozen=True)
class CurrentItem:
    """Refer to the current iteration item."""

    def __getattr__(self, key: str) -> Ref:
        if key.startswith("_"):
            raise AttributeError(key)
        from pipio.nodes.ref import Ref

        return Ref("__item__", (key,))


@dataclass(frozen=True)
class CurrentIndex:
    """Refer to the current iteration index."""


@dataclass(frozen=True)
class WhenClause:
    """Pair a condition with the steps it unlocks."""

    condition: Any
    steps: tuple


@dataclass(frozen=True)
class When:
    """Choose steps based on one or more conditions."""

    conditions: tuple[WhenClause, ...]
    otherwise: tuple | None = None


@dataclass(frozen=True)
class SkipIf:
    """Skip a step or block when a condition is true."""

    condition: Any
    step: Any


@dataclass(frozen=True)
class Throw:
    """Raise a named error from the pipeline."""

    error: Any


@dataclass(frozen=True)
class BoundFn:
    """A function with fixed keyword arguments."""

    fn: Any
    kwargs: tuple[tuple[str, Any], ...]


@dataclass(frozen=True)
class Transform:
    """Thread one value through a chain of steps."""

    source: Any
    steps: tuple


@dataclass(frozen=True)
class Loop:
    """Repeat while a condition stays truthy."""

    condition: Any
    steps: tuple


@dataclass(frozen=True)
class Until:
    """Repeat until a condition becomes truthy."""

    condition: Any
    steps: tuple


@dataclass(frozen=True)
class Repeat:
    """Repeat a block a fixed number of times."""

    count: Any
    steps: tuple


@dataclass(frozen=True)
class Parallel:
    """Run branches under a fault policy."""

    branches: tuple[tuple, ...]
    on_error: type


@dataclass(frozen=True)
class Attempt:
    """Wrap a step with recovery behavior."""

    step: Any
    otherwise: Any = None


@dataclass(frozen=True)
class Wrap:
    """Attach a behavior handler to a step or block."""

    handler: Any
    step: Any


@dataclass(frozen=True)
class Log:
    """Store a runtime message template and level."""

    template: str
    level: str = "INFO"


@dataclass(frozen=True)
class Measure:
    """Time a block of steps."""

    label: str
    steps: tuple


@dataclass(frozen=True)
class ResultWrite:
    """Declare one pipeline output."""

    key: str
    source: Any


@dataclass(frozen=True)
class ResultRead:
    """Read from the result namespace."""

    key: str


@dataclass(frozen=True)
class Result:
    """Declare one or more pipeline outputs."""

    writes: tuple["ResultWrite", ...]


@dataclass(frozen=True)
class Return:
    """Stop execution and exit the current scope."""

    outputs: Any = None


__all__ = [
    "Binding",
    "BindingBlock",
    "SideEffect",
    "Mutate",
    "Each",
    "CurrentItem",
    "CurrentIndex",
    "WhenClause",
    "When",
    "SkipIf",
    "Throw",
    "BoundFn",
    "Transform",
    "Loop",
    "Until",
    "Repeat",
    "Parallel",
    "Attempt",
    "Wrap",
    "Log",
    "Measure",
    "ResultWrite",
    "ResultRead",
    "Result",
    "Return",
]
