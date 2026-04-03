from dataclasses import FrozenInstanceError

import pytest

from pipio.behaviors import timeout, trace
from pipio.errors import NonRecoverableError, PipelineError
from pipio.nodes.core import Attempt, Binding, SideEffect, Throw, When, WhenClause, Wrap


def fetch_primary():
    """Fetch from the primary source."""

    return None


def fetch_fallback():
    """Fetch from the fallback source."""

    return None


def load_from_cache():
    """Load data from cache."""

    return None


def write():
    """Write data as a side effect."""

    return None


def test_attempt_is_a_frozen_dataclass_shape():
    """Attempt stores its step and recovery branch immutably."""

    node = Attempt(
        step=Binding(name="df", fn=fetch_primary),
        otherwise=Binding(name="df", fn=fetch_fallback),
    )

    assert node.step == Binding(name="df", fn=fetch_primary)
    assert node.otherwise == Binding(name="df", fn=fetch_fallback)

    with pytest.raises(FrozenInstanceError):
        node.otherwise = None


def test_attempt_stores_otherwise_forms_as_is():
    """Attempt preserves node, When, exception class, exception instance, and None."""

    when_node = When(
        conditions=(
            WhenClause(
                NonRecoverableError,
                (Throw(PipelineError("{entity}")),),
            ),
        ),
    )

    assert Attempt(step=Binding("df", fetch_primary), otherwise=Binding("df", fetch_fallback)).otherwise == Binding(
        "df",
        fetch_fallback,
    )
    assert Attempt(step=Binding("df", fetch_primary), otherwise=when_node).otherwise == when_node
    assert Attempt(step=Binding("df", fetch_primary), otherwise=NonRecoverableError).otherwise is NonRecoverableError
    error_instance = NonRecoverableError("failed: {entity}")
    assert Attempt(
        step=Binding("df", fetch_primary),
        otherwise=error_instance,
    ).otherwise is error_instance
    assert Attempt(step=Binding("df", fetch_primary)).otherwise is None


def test_wrap_is_a_frozen_dataclass_shape():
    """Wrap stores a handler and step immutably."""

    handler = timeout(30)
    node = Wrap(handler=handler, step=Binding(name="df", fn=fetch_primary))

    assert node.handler is handler
    assert node.step == Binding(name="df", fn=fetch_primary)

    with pytest.raises(FrozenInstanceError):
        node.step = SideEffect(write)


def test_wrap_accepts_single_node_and_tuple_steps():
    """Wrap stores either one node or a tuple block as its step."""

    single = Wrap(handler=timeout(30), step=Binding(name="df", fn=fetch_primary))
    block = Wrap(
        handler=trace("write"),
        step=(Binding(name="df", fn=fetch_primary), SideEffect(write)),
    )

    assert single.step == Binding(name="df", fn=fetch_primary)
    assert block.step == (Binding(name="df", fn=fetch_primary), SideEffect(write))
