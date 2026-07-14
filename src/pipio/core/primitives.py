from typing import Callable

from pipio.core.nodes import Call, Let, Binding

def call(fn: Callable, **kwargs) -> Call:
    return Call(fn=fn, kwargs=kwargs)

def let(**kwargs) -> Let:
    return Let(bindings=(Binding(k,v) for k,v in kwargs.items()))

