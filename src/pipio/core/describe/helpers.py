from pipio.core.describe.fmt import DescribeFmt
from pipio.core.nodes import Step

def kind(step:Step) -> str:
    return type(step).__name__

def stepi(i:int, fmt:DescribeFmt) -> str:
    w = fmt.ipad
    p = fmt.prefix
    return f"{i:{p}>{w}d}"

def header(i:int, level:int, *args, fmt:DescribeFmt) -> str:
    return "".join((
        fmt.pad(level),
        stepi(i, fmt),
        fmt.colon,
        *[str(x) + fmt.space for x in args]
    )).rstrip()

def hanging(level:int, *args, fmt:DescribeFmt) -> str:
    return "".join((
        fmt.pad(level),
        fmt.padi(),
        fmt.hanging * fmt.prefix,
        fmt.pipe,
        *args
    )).rstrip()

