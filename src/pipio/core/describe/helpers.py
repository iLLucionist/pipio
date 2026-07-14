from pipio.core.describe.fmt import DescribeFmt

def kind(step:Step) -> str:
    return type(step).__name__

def pad(fmt:DescribeFmt, negate:bool=True) -> str:
    subtract = fmt.indent if negate else 0
    return f"{' ' * (fmt.prefix - subtract)}"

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

