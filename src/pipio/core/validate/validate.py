from typing import TypeGuard, Any

from pipio.core.steps import Pipeline, Step

def is_step(x: Any) -> TypeGuard[Step]:
    """Determine if x is a step"""
    return isinstance(x, Step)

def is_pipeline(step: Step) -> TypeGuard[Pipeline]:
    """Determine if a step is actually a pipeline"""
    return isinstance(step, list)
