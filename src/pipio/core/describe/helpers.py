from keyword import iskeyword

from pipio.core.describe.fmt import DescribeFmt
from pipio.core.expressions import Attr, Key, Path, Ref
from pipio.core.ir import Value
from pipio.core.steps import Step


def path_segments(name: str, path: Path) -> str:
    """Convert a named path root and its segments as Python syntax."""

    source = f"ref({name!r})"

    for segment in path:
        match segment:
            case Attr(_name=attr_name):
                if attr_name.isidentifier() and not iskeyword(attr_name):
                    source = f"{source}.{attr_name}"
                else:
                    source = f"getattr({source}, {attr_name!r})"

            case Key(_key=key):
                source = f"{source}[{_key_to_path(key)}]"

    return source


def ref_to_path(expression: Ref) -> str:
    """Convert a Ref as Python syntax."""

    return path_segments(expression._name, expression._path)


def _key_to_path(key: object) -> str:
    match key:
        case Value(value=value):
            return repr(value)
        case Ref():
            return ref_to_path(key)
        case _:
            raise TypeError(f"unsupported key expression: {key!r}")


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
