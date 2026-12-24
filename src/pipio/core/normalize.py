from __future__ import annotations

from collections.abc import (
    Mapping,
    Sequence
)

from typing import (
    Any,
    Callable,
    Literal,
    TypeAlias,
    TypeGuard,
)

from pipio.core.expressions import (
    Expression,
    Ref,
)

from pipio.core.ir import Binding, Value, ErrorSpec

from pipio.core.steps import (
    Step,
    Call, CallKwargs,
    Let, BindableValue, LetBindings,
    Transform,
    State,
    Log,
    Throw,
    Label,
    Pipeline
)


def _name(value: object, *, position: str) -> str:
    """
    Validate an authored name-like field and return it unchanged.
    `position` names the input site for a precise construction-time error.
    """
    if not isinstance(value, str) or not value:
        raise TypeError(f"{position} must be a non-empty string; received {value!r}")
    return value


def _is_exception_type(value: object) -> TypeGuard[type[BaseException]]:
    """Return whether `value` is an exception class, not an instance."""
    return isinstance(value, type) and issubclass(value, BaseException)


def _literal_or_expression(value: object) -> Expression | Value:
    """Normalize literal value to Expression or Value."""

    if isinstance(value, (Expression, Value)):
        return value
    return Value(value)


def _fixed_kwargs(kwargs: Mapping[Any, object]) -> CallKwargs:
    """
    Normalize call keyword arguments into canonical call bindings.

    Converts each mapping entry into a `Binding`, validating keyword names and
    coercing values into either literal IR values or expressions. The input
    mapping's iteration order is preserved.
    """
    normalized: list[Binding[Expression | Value]] = []
    for name, value in kwargs.items():
        normalized.append(
            Binding(
                name=_name(name, position="call kwarg name"),
                value=_literal_or_expression(value),
            )
        )
    return tuple(normalized)


def _binding_value(value: object) -> BindableValue:
    """Normalize the right side of a let binding."""

    if isinstance(value, (Call, Transform, Expression, Value, State)):
        return value
    if isinstance(value, Step):
        raise TypeError(f"{type(value).__name__} cannot be used as a binding value")
    if callable(value):
        return Call(fn=value)
    return Value(value)


ErrorInput: TypeAlias = type[BaseException] | BaseException


def _error_spec(value: object) -> ErrorSpec:
    """Normalize authored exception input into behavior-free IR data."""

    if _is_exception_type(value):
        return ErrorSpec(exc_type=value)

    if isinstance(value, BaseException):
        return ErrorSpec(exc_type=type(value), template=str(value))

    raise TypeError(
        "an error must be an exception class or exception instance; "
        f"received {value!r}"
    )


def _let_bindings(kwargs: Mapping[str, object]) -> LetBindings:
    """Normalize all arg-value pairs of a let primitive."""
    normalized: list[Binding[BindableValue]] = []
    for name, value in kwargs.items():
        normalized.append(
            Binding(
                name=_name(name, position="binding name"),
                value=_binding_value(value),
            )
        )
    return tuple(normalized)


def normalize_call(
    fn: object,
    kwargs: Mapping[Any, object],
) -> Call:
    """Construct a deferred call with fixed keyword arguments."""
    if not callable(fn):
        raise TypeError(f"call target must be callable; received {fn!r}")
    return Call(fn=fn, kwargs=_fixed_kwargs(kwargs))


def normalize_let(kwargs: Mapping[str, object]) -> Let:
    """Introduce one or more ordered pipeline bindings."""
    if not kwargs:
        raise TypeError("let requires at least one binding")
    return Let(bindings=_let_bindings(kwargs))


def normalize_ref(name: str) -> Ref:
    """Read a pipeline binding by its literal binding name."""
    return Ref(_name=_name(name, position="ref name"))


def normalize_state(initial: object = None) -> State:
    """Make declaration for state store evaluated at run time."""
    if isinstance(initial, (Expression, Step, State)) or callable(initial):
        raise TypeError(
            "state initial value must be plain data, not an Expression, Step, "
            f"State, or callable; received {initial!r}"
        )

    return State(initial=initial)


def normalize_log(
    level: Literal["info", "warning", "error"],
    template: str,
) -> Log:
    """Make a log message of a level."""
    if level not in ("info", "warning", "error"):
        raise ValueError(f"unsupported log level: {level!r}")
    if not isinstance(template, str):
        raise TypeError(f"log template must be a string; received {template!r}")
    return Log(level=level, template=template)


def normalize_throw(error: ErrorInput) -> Throw:
    """Make a throw primitive IR representation."""
    return Throw(error=_error_spec(error))


StepInput:TypeAlias = Step | Callable[..., Any]
BlockInput: TypeAlias = StepInput | Sequence[StepInput]


def _as_step(value: object) -> Step:                       
    """Preserve existing steps, wrap bare callables in Call and
    reject invalid pipeline members."""
    if isinstance(value, Transform):
        raise TypeError("transform(...) is a binding value, not a pipeline step; bind it with let(...)")
    if isinstance(value, Step):                            
        return value
    if _is_exception_type(value):
        raise TypeError(f"an exception class is not a step: {value!r}")
    if callable(value):
        return Call(fn=value)                              
    raise TypeError(f"expected a step or callable; received {value!r}")


def _steps(
    value: object,
    member: Callable[[object], Step] = _as_step
) -> tuple[Step, ...]:
    """Normalize (list of) steps into a tuple using provided normalizer"""
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray)):
        return tuple(member(v) for v in value)
    return (member(value),)


def _pipeline(value: object) -> tuple[Step, ...]:          
    """Return a pipeline as a tuple of normalized steps."""
    return _steps(value, _as_step)


def normalize_label(label: str, body: BlockInput) -> Label:   
    """Make a label primitive IR representation."""
    return Label(label=_name(label, position="label"), body=_pipeline(body))



