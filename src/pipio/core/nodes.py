from typing import Union, Callable, Any, Literal
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Value:
    value: Any


@dataclass(frozen=True)
class Call:
    fn: Callable
    kwargs: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Ref:
    name: str


type BindingKind = Literal["Call", "Ref", "Value"]


@dataclass(frozen=True)
class Binding:
    name: str
    kind: BindingKind
    value: Call | Ref | Value


type Bindings = tuple[Binding, ...]


@dataclass(frozen=True)
class Let:
    bindings: Bindings


type Step = Union[
    Callable,
    Call,
    Let,
    Pipeline
]

type Pipeline = list[Step]


def kv_pair_to_binding(k:Any, v:Any) -> Binding:
    if callable(v):
        val = Call(v)
        kind = "Call"
    elif isinstance(v, Ref):
        val = v
        kind = "Ref"
    else:
        val = Value(v)
        kind = "Value"
    return Binding(k, kind, val)

def kwargs_to_bindings(kwargs: dict[str, Any]) -> Bindings:
    bindings = tuple(kv_pair_to_binding(k, v) for k,v in kwargs.items())
    return bindings
