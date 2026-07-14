from pipio.core.describe.fmt import DescribeFmt
from pipio.core.nodes import Let
from pipio.core.describe.helpers import (
    kind, pad, stepi, header
)

type Describers = dict[str, Callable]

def describe_let(i:int, step:Let, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step), fmt=fmt))

def describe_call(i:int, step:Let, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step), fmt=fmt))

DEFAULT_DESCRIBERS:Describers = {
    "Let": describe_let,
    "Call": describe_call
}
