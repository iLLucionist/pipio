from collections.abc import Callable
from functools import wraps
from inspect import Parameter, signature
from itertools import product
from typing import TypeVar

T = TypeVar("T")
type Vec[T] = T


def _is_vec_annotation(annotation) -> bool:
    """Determine whether argument type is a Vec."""
    return getattr(annotation, "__origin__", None) is Vec


def _vector_values(value) -> tuple:
    if isinstance(value, str | bytes):
        return (value,)

    try:
        return tuple(value)
    except TypeError:
        return (value,)


def _call_with_arguments(fn: Callable, parameters, arguments, vectorized_names) -> object:
    args = []
    kwargs = {}

    for name, parameter in parameters.items():
        if name not in arguments:
            continue

        value = arguments[name]
        match parameter.kind:
            case Parameter.POSITIONAL_ONLY:
                args.append(value)
            case Parameter.POSITIONAL_OR_KEYWORD:
                kwargs[name] = value
            case Parameter.VAR_POSITIONAL:
                if name in vectorized_names:
                    args.append(value)
                else:
                    args.extend(value)
            case Parameter.KEYWORD_ONLY:
                kwargs[name] = value
            case Parameter.VAR_KEYWORD:
                kwargs.update(value)

    return fn(*args, **kwargs)


def vectorize(fn: Callable) -> Callable:
    """Return original fn as a vectorized callable.

    This currently preserves Python's full calling model, which makes the
    implementation more mechanical than the pipeline DSL may ultimately need.
    Consider narrowing vectorized functions to named parameters later for a
    smaller, more functional implementation.
    """
    sig = signature(fn)
    parameters = sig.parameters
    vectorized_names = tuple(
        name
        for name, parameter in parameters.items()
        if _is_vec_annotation(parameter.annotation)
    )

    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not vectorized_names:
            return fn(*args, **kwargs)

        bound = sig.bind(*args, **kwargs)
        bound.apply_defaults()

        names = tuple(name for name in vectorized_names if name in bound.arguments)
        if not names:
            return fn(*args, **kwargs)

        vectors = tuple(_vector_values(bound.arguments[name]) for name in names)
        results = []

        for values in product(*vectors):
            arguments = dict(bound.arguments)
            arguments.update(zip(names, values, strict=True))
            results.append(_call_with_arguments(fn, parameters, arguments, names))

        return tuple(results)

    return wrapper
