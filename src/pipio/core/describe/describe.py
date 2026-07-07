from .describers import DEFAULT_DESCRIBERS
from .fmt import DEFAULT_DESCRIBE_FMT

def describe(
    pipeline:Pipeline,
    *,
    describers:Describers = DEFAULT_DESCRIBERS,
    fmt:Fmt = DEFAULT_DESCRIBE_FMT,
    level:int = 0
):
    for i, step in enumerate(pipeline):
        kind = type(step).__name__
        fn = describers.get(
            kind,
            lambda *_: print("No describer for this step type.")
        )
        fn(i, step, level, fmt)
