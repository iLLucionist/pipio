from typing import Union, Callable, Any, List
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Call:
    fn: Callable
    kwargs: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class Binding:
    name: str
    value: Callable | Any

@dataclass(frozen=True)
class Let:
    bindings: tuple[Binding, ...]

type Step = Union[
    Callable,
    Call,
    Let,
    List
]

type Pipeline = list[Step]

