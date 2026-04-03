from pipio import attempt, let, throw, use, when
from pipio.behaviors import timeout, trace
from pipio.errors import NonRecoverableError, NotFoundError, PipelineError
from pipio.nodes.core import Attempt, Binding, SideEffect, Throw, When, WhenClause, Wrap


def fetch_primary():
    """Fetch from the primary source."""

    return None


def fetch_fallback():
    """Fetch from the fallback source."""

    return None


def fetch():
    """Fetch from the main source."""

    return None


def load_from_cache():
    """Load data from cache."""

    return None


def transform_data():
    """Transform data before writing."""

    return None


def write():
    """Write transformed data."""

    return None


def test_attempt_accepts_step_node_otherwise():
    """attempt() stores a fallback step node unchanged."""

    node = attempt(let(df=fetch_primary), otherwise=let(df=fetch_fallback))

    assert node == Attempt(
        step=Binding(name="df", fn=fetch_primary),
        otherwise=Binding(name="df", fn=fetch_fallback),
    )


def test_attempt_accepts_exception_class_and_instance():
    """attempt() stores exception classes and instances unchanged."""

    assert attempt(let(df=fetch), otherwise=NonRecoverableError) == Attempt(
        step=Binding(name="df", fn=fetch),
        otherwise=NonRecoverableError,
    )
    error_instance = NonRecoverableError("failed: {entity}")
    assert attempt(
        let(df=fetch),
        otherwise=error_instance,
    ) == Attempt(step=Binding(name="df", fn=fetch), otherwise=error_instance)


def test_attempt_accepts_when_node_otherwise():
    """attempt() stores a When recovery node unchanged."""

    recovery_when = when(
        (NotFoundError, [let(df=load_from_cache)]),
        (NonRecoverableError, [throw(PipelineError("{entity}"))]),
    )
    node = attempt(
        let(df=fetch),
        otherwise=recovery_when,
    )

    assert node == Attempt(step=Binding(name="df", fn=fetch), otherwise=recovery_when)


def test_use_with_single_behavior_wraps_a_single_step():
    """use() wraps one step directly when given one behavior."""

    handler = timeout(30)
    node = use(handler, let(df=fetch))

    assert node == Wrap(
        handler=handler,
        step=Binding(name="df", fn=fetch),
    )


def test_use_with_behavior_list_nests_wraps_in_documented_order():
    """use([b1, b2], step) yields Wrap(b1, Wrap(b2, step))."""

    outer = timeout(30)
    inner = trace("fetch")
    node = use([outer, inner], let(df=fetch))

    assert node == Wrap(
        handler=outer,
        step=Wrap(
            handler=inner,
            step=Binding(name="df", fn=fetch),
        ),
    )


def test_use_normalizes_step_lists_to_tuples_before_wrapping():
    """use() converts step lists into tuples before applying Wrap."""

    handler = timeout(120)
    node = use(handler, [let(df=transform_data), let(_=write)])

    assert node == Wrap(
        handler=handler,
        step=(
            Binding(name="df", fn=transform_data),
            SideEffect(fn=write),
        ),
    )


def test_use_wraps_step_blocks_under_multiple_behaviors():
    """use() nests behaviors around a tuple block in the documented order."""

    outer = timeout(120)
    inner = trace("write")
    node = use([outer, inner], [let(count=write)])

    assert node == Wrap(
        handler=outer,
        step=Wrap(
            handler=inner,
            step=(Binding(name="count", fn=write),),
        ),
    )
