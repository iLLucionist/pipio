import pytest

from pipio.behaviors import WrapHandler, circuit_breaker, throttle, timeout, trace
from pipio.errors import (
    NonRecoverableError,
    NotFoundError,
    ParallelStateConflict,
    PipelineError,
    RateLimitError,
    RetryableError,
)
from pipio.fault import Continue, Halt


def test_fault_types_are_distinct_and_exported():
    """Fault markers stay separate, construct cleanly, and carry no state."""

    halt = Halt()
    cont = Continue()

    assert Halt is not Continue
    assert isinstance(halt, Halt)
    assert isinstance(cont, Continue)
    assert halt.__dict__ == {}
    assert cont.__dict__ == {}


def test_pipeline_error_stores_summary_and_cause():
    """PipelineError keeps the failure context nearby."""

    cause = ValueError("root cause")
    err = PipelineError("boom", summary={"status": "partial"}, cause=cause)

    assert str(err) == "boom"
    assert err.summary == {"status": "partial"}
    assert err.cause is cause


def test_rate_limit_error_is_retryable():
    """Rate limits still count as retryable failures."""

    assert issubclass(RateLimitError, RetryableError)


@pytest.mark.parametrize(
    ("error_type"),
    [NotFoundError, NonRecoverableError, ParallelStateConflict],
)
def test_other_error_types_are_importable(error_type):
    """Named error types construct like normal exceptions."""

    err = error_type("x")
    assert isinstance(err, Exception)
    assert str(err) == "x"


@pytest.mark.parametrize(
    ("factory", "value", "attr_name"),
    [
        (timeout, 3.5, "seconds"),
        (trace, "fetch", "name"),
        (throttle, 10.0, "rate"),
        (circuit_breaker, 4, "threshold"),
    ],
)
def test_behavior_factories_return_wrap_handlers(factory, value, attr_name):
    """Behavior factories return protocol-shaped wrappers."""

    handler = factory(value)

    assert isinstance(handler, WrapHandler)
    assert getattr(handler, attr_name) == value


@pytest.mark.parametrize(
    ("handler"),
    [timeout(1.0), trace("fetch"), throttle(2.0), circuit_breaker(3)],
)
def test_behavior_stubs_expose_no_op_protocol_methods(handler):
    """Behavior stubs implement the full protocol as no-ops."""

    assert handler.before({"step": "x"}) is None
    assert handler.after({"step": "x"}) is None
    assert handler.on_error({"step": "x"}, ValueError("boom")) is None


def test_foundation_modules_define_expected_exports():
    """Foundation modules export the intended public names."""

    import pipio.behaviors as behaviors
    import pipio.errors as errors
    import pipio.fault as fault

    assert behaviors.__all__ == [
        "WrapHandler",
        "timeout",
        "trace",
        "throttle",
        "circuit_breaker",
    ]
    assert errors.__all__ == [
        "PipelineError",
        "RetryableError",
        "RateLimitError",
        "NotFoundError",
        "NonRecoverableError",
        "ParallelStateConflict",
    ]
    assert fault.__all__ == ["Halt", "Continue"]
