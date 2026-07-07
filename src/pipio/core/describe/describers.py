from .fmt import DescribeFmt
from pipio.core.nodes import Let

def describe_let(i:int, step:Let, level:int, fmt:DescribeFmt):
    print(header(i, level, kind(step), fmt=fmt))

DEFAULT_DESCRIBERS = {
    "Let": describe_let
}
