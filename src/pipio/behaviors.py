from typing import Any, Protocol, runtime_checkable


@runtime_checkable
class WrapHandler(Protocol):
    """A thin layer around a step."""

    def before(self, ctx: Any) -> None: ...

    def after(self, ctx: Any) -> None: ...

    def on_error(self, ctx: Any, error: Exception) -> None: ...


class _StubHandler:
    """A quiet behavior that only carries shape."""

    def before(self, ctx) -> None:
        pass

    def after(self, ctx) -> None:
        pass

    def on_error(self, ctx, error) -> None:
        pass


class _Timeout(_StubHandler):
    """Carries a timeout budget."""

    def __init__(self, seconds: float):
        self.seconds = seconds


class _Trace(_StubHandler):
    """Carries a trace label."""

    def __init__(self, name: str):
        self.name = name


class _Throttle(_StubHandler):
    """Carries a rate limit."""

    def __init__(self, rate: float):
        self.rate = rate


class _CircuitBreaker(_StubHandler):
    """Carries a failure threshold."""

    def __init__(self, threshold: int):
        self.threshold = threshold


def timeout(seconds: float) -> WrapHandler:
    """Build a timeout behavior."""

    return _Timeout(seconds)


def trace(name: str) -> WrapHandler:
    """Build a trace behavior."""

    return _Trace(name)


def throttle(rate: float) -> WrapHandler:
    """Build a throttle behavior."""

    return _Throttle(rate)


def circuit_breaker(threshold: int) -> WrapHandler:
    """Build a circuit breaker behavior."""

    return _CircuitBreaker(threshold)


__all__ = [
    "WrapHandler",
    "timeout",
    "trace",
    "throttle",
    "circuit_breaker",
]
