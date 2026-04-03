import pipio
import pipio.behaviors as behaviors
import pipio.errors as errors
import pipio.fault as fault
import pipio.nodes as nodes
import pipio.primitives as primitives
import pipio.run as run_api
from pipio import (
    NonRecoverableError,
    NotFoundError,
    ParallelStateConflict,
    PipelineError,
    RateLimitError,
    RetryableError,
    attempt,
    call,
    each,
    error,
    i,
    item,
    let,
    log,
    loop,
    measure,
    mutate,
    parallel,
    ref,
    repeat,
    result,
    return_,
    skip_if,
    state,
    throw,
    transform,
    until,
    use,
    warn,
    when,
)


def test_top_level_exports_current_implemented_surface():
    """The top-level package exports the current public surface."""

    assert pipio.__all__ == [
        "ref",
        "state",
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
        "PipelineError",
        "RetryableError",
        "RateLimitError",
        "NotFoundError",
        "NonRecoverableError",
        "ParallelStateConflict",
    ]
    assert pipio.__version__ == "0.1.0"

    assert pipio.ref is ref
    assert pipio.state is state
    assert pipio.let is let
    assert pipio.mutate is mutate
    assert pipio.each is each
    assert pipio.item is item
    assert pipio.i is i
    assert pipio.when is when
    assert pipio.skip_if is skip_if
    assert pipio.throw is throw
    assert pipio.transform is transform
    assert pipio.call is call
    assert pipio.loop is loop
    assert pipio.until is until
    assert pipio.repeat is repeat
    assert pipio.parallel is parallel
    assert pipio.attempt is attempt
    assert pipio.use is use
    assert pipio.log is log
    assert pipio.warn is warn
    assert pipio.error is error
    assert pipio.measure is measure
    assert pipio.result is result
    assert pipio.return_ is return_
    assert pipio.PipelineError is PipelineError
    assert pipio.RetryableError is RetryableError
    assert pipio.RateLimitError is RateLimitError
    assert pipio.NotFoundError is NotFoundError
    assert pipio.NonRecoverableError is NonRecoverableError
    assert pipio.ParallelStateConflict is ParallelStateConflict


def test_top_level_package_does_not_reexport_non_public_modules():
    """The top-level package keeps non-public modules out of __all__."""

    assert "behaviors" not in pipio.__all__
    assert "fault" not in pipio.__all__
    assert "run" not in pipio.__all__
    assert "nodes" not in pipio.__all__


def test_primitives_module_exports_current_implemented_surface():
    """The primitives package re-exports the implemented constructors."""

    assert primitives.__all__ == [
        "ref",
        "state",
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
    assert primitives.ref is ref
    assert primitives.state is state
    assert primitives.let is let
    assert primitives.mutate is mutate
    assert primitives.each is each
    assert primitives.item is item
    assert primitives.i is i
    assert primitives.when is when
    assert primitives.skip_if is skip_if
    assert primitives.throw is throw
    assert primitives.transform is transform
    assert primitives.call is call
    assert primitives.loop is loop
    assert primitives.until is until
    assert primitives.repeat is repeat
    assert primitives.parallel is parallel
    assert primitives.attempt is attempt
    assert primitives.use is use
    assert primitives.log is log
    assert primitives.warn is warn
    assert primitives.error is error
    assert primitives.measure is measure
    assert primitives.result is result
    assert primitives.return_ is return_


def test_nodes_module_exports_current_node_surface():
    """The nodes package exposes the current node types."""

    expected = {
        "Node",
        "Binding",
        "BindingBlock",
        "SideEffect",
        "Mutate",
        "Each",
        "CurrentItem",
        "CurrentIndex",
        "WhenClause",
        "When",
        "SkipIf",
        "Throw",
        "BoundFn",
        "Transform",
        "Loop",
        "Until",
        "Repeat",
        "Parallel",
        "Attempt",
        "Wrap",
        "Log",
        "Measure",
        "ResultWrite",
        "ResultRead",
        "Result",
        "Return",
        "Ref",
        "RefSet",
        "Predicate",
        "BinaryPredicate",
        "StateRead",
    }

    assert set(nodes.__all__) == expected
    for name in expected:
        assert hasattr(nodes, name)


def test_foundation_modules_are_importable_from_their_own_packages():
    """Foundation modules remain importable directly."""

    assert behaviors.timeout is pipio.behaviors.timeout
    assert errors.PipelineError is PipelineError


def test_run_module_exports_the_runtime_support_surface():
    """The run module exposes the documented runtime support API."""

    assert run_api.__all__ == [
        "FrozenState",
        "State",
        "RunSummary",
        "Context",
        "run",
        "validate",
        "describe",
    ]
    for name in run_api.__all__:
        assert hasattr(run_api, name)
    assert fault.Halt.__name__ == "Halt"


def test_top_level_and_primitives_exports_cover_all_twenty_four_primitives():
    """The top-level and primitives packages each expose all 24 primitives."""

    primitive_names = [
        "ref",
        "state",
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

    assert [name for name in pipio.__all__ if name in primitive_names] == primitive_names
    assert primitives.__all__ == primitive_names
