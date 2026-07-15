from typing import TypeGuard

from pipio.core.nodes import Pipeline, Step

def is_pipeline(step: Step) -> TypeGuard[Pipeline]:
    """Determine if a step is actually a pipeline"""
    return isinstance(step, list)
