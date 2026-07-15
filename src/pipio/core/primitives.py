from typing import Callable

from pipio.core.nodes import Call, Let, kwargs_to_bindings

def call(fn: Callable, **kwargs) -> Call:
    """Primitive to make function calls with args specified"""
    return Call(fn=fn, kwargs=kwargs)

def let(**kwargs) -> Let:
    return Let(bindings=kwargs_to_bindings(kwargs))

