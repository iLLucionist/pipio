from pipio.core.describe.describers import DEFAULT_DESCRIBERS
from pipio.core.describe.fmt import DEFAULT_DESCRIBE_FMT
from pipio.core.nodes import Pipeline, Step

def _is_pipeline(step: Step) -> bool:
    """Determine if a step is actually a pipeline"""
    return isinstance(step, list)


def describe(
    pipeline:Pipeline,
    *,
    describers:Describers = DEFAULT_DESCRIBERS,
    fmt:Fmt = DEFAULT_DESCRIBE_FMT,
    level:int = 0
):
    for i, step in enumerate(pipeline):
        is_pipeline = _is_pipeline(step)
        kind = type(step).__name__ if not is_pipeline else "Pipeline"
        fn = describers.get(
            kind,
            lambda *_: print("No describer for this step type.")
        )
        fn(i, step, level, fmt)
        if is_pipeline:
            sub_pipeline = step
            describe(
                sub_pipeline,
                describers=describers,
                fmt=fmt,
                level=level+1
            )
