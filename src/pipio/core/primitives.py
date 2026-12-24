from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Callable, overload

from pipio.core.normalize import (
    normalize_call,
    normalize_let,
    normalize_ref,
    normalize_state,
    normalize_log,
    ErrorInput,
    normalize_throw,
    BlockInput,
    normalize_label
)

from pipio.core.steps import (
    Call,
    Let,
    Mutate,
    State,
    Break,
    Log,
    Throw,
    Label
)

from pipio.core.expressions import (
    Ref,
    Index,
    Item,
)


def let(**kwargs: object) -> Let:
    """Primitive to define one or multiple bindings"""
    return normalize_let(kwargs)


def ref(name: str) -> Ref:
    """Primitive to reference a binding"""
    return normalize_ref(name)


def call(fn: Callable[..., Any], **kwargs: object) -> Call:
    """Primitive to make function calls with args specified"""
    return normalize_call(fn, kwargs)


def item() -> Item:
    """Primitive that binds to current item in each-primitive"""
    return Item()


def i() -> Index:
    """Primitive that binds to current index in each-primitive"""
    return Index()


def break_() -> Break:
    return Break()


def log(template: str) -> Log:
    return normalize_log("info", template)


def warn(template: str) -> Log:
    return normalize_log("warning", template)


def error(template: str) -> Log:
    return normalize_log("error", template)


def mutate(target: Ref | str, next_value: Any) -> Mutate:
    """Primitive to update ref to next value"""
    if isinstance(target, str):
        _target = Ref(target)
    if not isinstance(target, Ref):
        raise TypeError("Cannot mutate a non-ref")
    return Mutate(target=_target, next_value=next_value)


def state(initial: object = None) -> State:
    return normalize_state(initial)


def throw(error: ErrorInput) -> Throw:
    return normalize_throw(error)


def label(name: str, body: BlockInput) -> Label:            
    return normalize_label(name, body)
