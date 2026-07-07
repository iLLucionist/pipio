from dataclasses import dataclass, field
import dataclasses

from typing import Callable, Any, Protocol
from pipio.core.nodes import Pipeline
from pipio.core.nodes import Step, Let

type Describers = dict[str, Callable]



DESCRIBERS = {
    "Let": describe_let
}

def kind(step:Step) -> str:
    return type(step).__name__

def pad(fmt:DescribeFmt, negate:bool=True) -> str:
    subtract = fmt.indent if negate else 0
    return f"{' ' * (fmt.prefix - subtract)}"

def stepi(i:int, fmt:DescribeFmt) -> str:
    w = fmt.ipad
    return f"{i:>{w}d}"

def header(i:int, level:int, *args, fmt:DescribeFmt) -> str:
    return "".join((
        fmt.pad(level),
        stepi(i, fmt),
        fmt.colon,
        *args
    ))

