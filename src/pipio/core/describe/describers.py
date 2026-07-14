from pipio.core.describe.fmt import DescribeFmt
from pipio.core.nodes import Let, Call, Pipeline
from pipio.core.describe.helpers import (
    kind, pad, stepi, header
)

type Describers = dict[str, Callable]

def describe_let(i:int, step:Let, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step), fmt=fmt))

def describe_call(i:int, step:Call, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step), fmt=fmt))

def describe_pipeline(i:int, pipeline:Pipeline, level:int, fmt:DescribeFmt):
    nsteps = len(pipeline)
    print(header(i, level, f"Sub pipeline of {nsteps:d} steps", fmt=fmt))

DEFAULT_DESCRIBERS:Describers = {
    "Let": describe_let,
    "Call": describe_call,
    "Pipeline": describe_pipeline
}
