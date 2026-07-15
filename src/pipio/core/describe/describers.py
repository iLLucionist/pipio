from typing import Callable

from pipio.core.describe.fmt import DescribeFmt
from pipio.core.nodes import Let, Call, Pipeline, Ref, Value
from pipio.core.describe.helpers import (
    kind, header, hanging
)

type Describers = dict[str, Callable]

def describe_let(i:int, step:Let, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step).upper(), fmt=fmt))
    for binding in step.bindings:
        match binding.value:
            case Call(fn=fn):
                str_ = f"{binding.name} = '{fn}' (function call)"
            case Value(value=value):
                str_ = f"{binding.name} = '{value}' (value)"
            case Ref(name=name):
                str_ = f"{binding.name} = '{name}' (ref)"

        print(hanging(level, str_, fmt=fmt))

def describe_call(i:int, step:Call, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step).upper(), fmt=fmt))

def describe_pipeline(i:int, pipeline:Pipeline, level:int, fmt:DescribeFmt):
    nsteps = len(pipeline)
    print(header(i, level, f"Sub pipeline of {nsteps:d} steps", fmt=fmt))

DEFAULT_DESCRIBERS:Describers = {
    "Let": describe_let,
    "Call": describe_call,
    "Pipeline": describe_pipeline
}
