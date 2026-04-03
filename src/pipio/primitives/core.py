from __future__ import annotations

from pipio.fault import Halt
from pipio.nodes.core import (
    Attempt,
    Binding,
    BindingBlock,
    BoundFn,
    CurrentIndex,
    CurrentItem,
    Each,
    Log,
    Loop,
    Measure,
    Mutate,
    Parallel,
    Repeat,
    Result,
    ResultRead,
    ResultWrite,
    Return,
    SkipIf,
    SideEffect,
    Transform,
    Throw,
    Until,
    Wrap,
    When,
    WhenClause,
)
from pipio.nodes.ref import Ref, StateRead


def let(**kwargs) -> Binding | BindingBlock | SideEffect:
    """Introduce one or more values into the pipeline."""

    if not kwargs:
        raise ValueError("let() requires at least one argument")
    if len(kwargs) == 1:
        (name, fn), = kwargs.items()
        if name == "_":
            return SideEffect(fn=fn)
        return Binding(name=name, fn=fn)
    return BindingBlock(
        bindings=tuple(Binding(name=name, fn=fn) for name, fn in kwargs.items())
    )


def mutate(target: Ref, fn) -> Mutate:
    """Write through a ref path on purpose."""

    return Mutate(target=target, fn=fn)


def each(source, steps: list) -> Each:
    """Iterate over a collection source."""

    return Each(source=source, steps=tuple(steps))


def item() -> CurrentItem:
    """Refer to the current iteration value."""

    return CurrentItem()


def i() -> CurrentIndex:
    """Refer to the current iteration index."""

    return CurrentIndex()


def when(*args, otherwise=None) -> When:
    """Build a conditional branch node."""

    otherwise_tuple = tuple(otherwise) if isinstance(otherwise, list) else otherwise

    if args and all(isinstance(arg, tuple) and len(arg) == 2 for arg in args):
        clauses = tuple(
            WhenClause(
                condition=condition,
                steps=tuple(steps) if isinstance(steps, list) else (steps,),
            )
            for condition, steps in args
        )
        return When(conditions=clauses, otherwise=otherwise_tuple)

    condition = args[0]
    steps_raw = args[1] if len(args) > 1 else []
    steps = tuple(steps_raw) if isinstance(steps_raw, list) else (steps_raw,)
    return When(
        conditions=(WhenClause(condition=condition, steps=steps),),
        otherwise=otherwise_tuple,
    )


def skip_if(condition, step) -> SkipIf:
    """Build a conditional skip node."""

    return SkipIf(condition=condition, step=tuple(step) if isinstance(step, list) else step)


def throw(error) -> Throw:
    """Build a named raise step."""

    return Throw(error=error)


def transform(source, *steps) -> Transform:
    """Thread a value through a chain of steps."""

    return Transform(source=source, steps=tuple(steps))


def call(fn, **kwargs) -> BoundFn:
    """Fix keyword arguments at definition time."""

    return BoundFn(fn=fn, kwargs=tuple(sorted(kwargs.items())))


def loop(condition, steps: list) -> Loop:
    """Repeat while a condition is truthy."""

    return Loop(condition=condition, steps=tuple(steps))


def until(condition, steps: list) -> Until:
    """Repeat until a condition becomes truthy."""

    return Until(condition=condition, steps=tuple(steps))


def repeat(count, steps: list) -> Repeat:
    """Repeat a block a fixed number of times."""

    return Repeat(count=count, steps=tuple(steps))


def parallel(*branches, on_error=Halt) -> Parallel:
    """Run branches under a fault policy."""

    return Parallel(
        branches=tuple(tuple(branch) for branch in branches),
        on_error=on_error,
    )


def attempt(step, otherwise=None) -> Attempt:
    """Wrap a step with error recovery."""

    return Attempt(step=step, otherwise=otherwise)


def use(behaviors, step) -> Wrap:
    """Attach one or more behavior handlers to a step or block."""

    if not isinstance(behaviors, (list, tuple)):
        behaviors = [behaviors]
    result = tuple(step) if isinstance(step, list) else step
    for behavior in reversed(behaviors):
        result = Wrap(handler=behavior, step=result)
    return result


def log(template: str) -> Log:
    """Build an INFO log node."""

    return Log(template=template, level="INFO")


def warn(template: str) -> Log:
    """Build a WARNING log node."""

    return Log(template=template, level="WARNING")


def error(template: str) -> Log:
    """Build an ERROR log node."""

    return Log(template=template, level="ERROR")


def measure(label: str, steps: list) -> Measure:
    """Build a timed block node."""

    return Measure(label=label, steps=tuple(steps))


def result(*args) -> Result | ResultRead:
    """Declare outputs or read from the result namespace."""

    if len(args) == 1 and isinstance(args[0], str):
        return ResultRead(key=args[0])

    if len(args) == 1 and isinstance(args[0], Ref):
        return Result(writes=(ResultWrite(key=args[0].name, source=args[0]),))

    if len(args) == 1 and isinstance(args[0], StateRead):
        return Result(writes=(ResultWrite(key=args[0].key, source=args[0]),))

    if len(args) == 1 and isinstance(args[0], dict):
        return Result(
            writes=tuple(ResultWrite(key=key, source=value) for key, value in args[0].items())
        )

    if len(args) == 2 and isinstance(args[0], str):
        return Result(writes=(ResultWrite(key=args[0], source=args[1]),))

    if args and all(isinstance(arg, tuple) and len(arg) == 2 for arg in args):
        return Result(writes=tuple(ResultWrite(key=key, source=value) for key, value in args))

    raise ValueError(f"result() called with unrecognised arguments: {args}")


def return_(*args) -> Return:
    """Stop execution and optionally declare outputs."""

    if not args:
        return Return(outputs=None)
    return Return(outputs=args)


__all__ = [
    "let",
    "mutate",
    "each",
    "item",
    "i",
    "when",
    "skip_if",
    "throw",
    "transform",
    "call",
    "loop",
    "until",
    "repeat",
    "parallel",
    "attempt",
    "use",
    "log",
    "warn",
    "error",
    "measure",
    "result",
    "return_",
]
