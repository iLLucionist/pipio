"""The canonical structural fold over IR.

`structural_key` folds an IR node into a hashable nested tuple that ignores
step identity: two nodes describe the same program iff their keys are equal.
Core canonical forms (Let, Call, Mutate, the predicate/read shapes) get an
explicit arm each. An unmatched Expression fails loud — expressions have a
`__bool__` trap (predicate-building `==`), so silently falling through to
identity comparison would be a correctness bug, not just a missing feature.
An unmatched Step instead falls back to a generic field fold: extension
authors add new Step subclasses per the extension model's promise that doing
so never touches the runner (pipio_extension_v4.md §2, "The complete
extension surface": "None of the nine rows require subclassing. None
require modifying the runner.") — that promise extends to core, so a
third-party step must be comparable/hashable with zero changes here. Step
carries no symbolic behavior, so generic field-recursion is safe: any
Expression nested inside still routes through the arms/guard above via the
recursive call.

A node of any type may opt out of both the explicit arms and the generic
fallback by defining `__structural_key__(self)`, checked first. This is the
override point for a node that needs non-default structural comparison (e.g.
excluding a transient field) without a core change — the generic fallback
covers the common case; this covers everything else, in the node's own code.

`equals`/`not_equals` are the comparison spelling for IR. Steps keep default
identity `==` (dataclass `eq=False`) and expressions keep symbolic `==`, so
"same program" always reads `equals(a, b)`.
"""
from __future__ import annotations

from dataclasses import fields
from typing import Any

from pipio.core.expressions import Attr, Expression, Key, Ref
from pipio.core.ir import Binding, ErrorSpec, Value
from pipio.core.predicates import (
    BinaryPredicateExpression,
    UnaryPredicateExpression,
)
from pipio.core.steps import Call, Let, Mutate, Step


def structural_key(node: Any) -> Any:
    match node:
        case _ if hasattr(node, "__structural_key__"):
            return node.__structural_key__()
        case Let(bindings=b):
            return ("Let", structural_key(b))
        case Call(fn=f, kwargs=kw):
            return ("Call", f, structural_key(kw))
        case Mutate(target=t, next_value=v):
            return ("Mutate", structural_key(t), structural_key(v))
        case Binding(name=n, value=v):
            return ("Binding", n, structural_key(v))
        case BinaryPredicateExpression(left=l, right=r):
            return (type(node).__name__, structural_key(l), structural_key(r))
        case UnaryPredicateExpression(operand=o):
            return (type(node).__name__, structural_key(o))
        case Ref(_name=n, _path=p):
            return ("Ref", n, structural_key(p))
        case Attr(_name=n):
            return ("Attr", n)
        case Key(_key=k):
            return ("Key", structural_key(k))
        case Value(value=v):
            # Payload type is part of the key: True/1/1.0 are different programs,
            # and the repr surrogate for an unhashable payload must not collide
            # with an equal-looking str payload.
            try:
                hash(v)
            except TypeError:
                return ("Value", type(v).__name__, repr(v))
            return ("Value", type(v).__name__, v)
        case ErrorSpec(exc_type=t, template=m):
            return ("ErrorSpec", t, m)
        case Expression():
            raise TypeError(f"structural_key: no arm for {type(node).__name__}")
        case Step():
            return (type(node).__name__,) + tuple(
                (f.name, structural_key(getattr(node, f.name)))
                for f in fields(node)
                if f.name != "id"
            )
        case tuple() | list():
            return tuple(structural_key(x) for x in node)
        case _:
            return node


def equals(a: Any, b: Any) -> bool:
    """True iff `a` and `b` describe the same program (step identity ignored)."""
    return structural_key(a) == structural_key(b)


def not_equals(a: Any, b: Any) -> bool:
    return not equals(a, b)
