from pipio.core.validate import is_pipeline
from pipio.core.describe.describers import DEFAULT_DESCRIBERS, Describers
from pipio.core.describe.fmt import DEFAULT_DESCRIBE_FMT, DescribeFmt
from pipio.core.steps import Pipeline



def describe(
    pipeline:Pipeline,
    *,
    describers:Describers = DEFAULT_DESCRIBERS,
    fmt:DescribeFmt = DEFAULT_DESCRIBE_FMT,
    level:int = 0
):
    for i, step in enumerate(pipeline):
        kind = type(step).__name__ if not is_pipeline(step) else "Pipeline"
        fn = describers.get(
            kind,
            lambda *_: print("No describer for this step type.")
        )
        fn(i, step, level, fmt)
        if is_pipeline(step):
            sub_pipeline:Pipeline = step
            describe(
                sub_pipeline,
                describers=describers,
                fmt=fmt,
                level=level+1
            )
