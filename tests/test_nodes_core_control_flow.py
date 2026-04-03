from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import Loop, Repeat, SideEffect, Until
from pipio.nodes.ref import BinaryPredicate, Predicate, Ref, StateRead


def fetch():
    """Fetch one batch for control-flow examples."""

    return None


def process():
    """Process one fetched batch."""

    return None


def wait():
    """Pause between control-flow iterations."""

    return None


def check():
    """Check whether a loop condition changed."""

    return None


def ping():
    """Emit a fixed repeat side effect."""

    return None


def compute_batch_count():
    """Compute the repeat count dynamically."""

    return None


def test_loop_is_a_frozen_dataclass_shape():
    """Loop stores its condition and steps immutably."""

    node = Loop(condition="has_more", steps=(SideEffect(process),))

    assert node.condition == "has_more"
    assert node.steps == (SideEffect(process),)

    with pytest.raises(FrozenInstanceError):
        node.condition = "done"


def test_loop_accepts_all_documented_condition_forms():
    """Loop accepts string, Ref, Predicate, BinaryPredicate, and StateRead conditions."""

    string_node = Loop(condition="has_more", steps=(SideEffect(process),))
    ref_node = Loop(condition=Ref("config", ("enabled",)), steps=(SideEffect(process),))
    predicate_node = Loop(condition=Ref("count") > 0, steps=(SideEffect(process),))
    binary_node = Loop(
        condition=(Ref("has_more") == True) & (StateRead("retry_count") < 3),
        steps=(SideEffect(process),),
    )
    state_node = Loop(condition=StateRead("has_more"), steps=(SideEffect(process),))

    assert string_node.condition == "has_more"
    assert ref_node.condition == Ref("config", ("enabled",))
    assert predicate_node.condition == Predicate(Ref("count"), ">", 0)
    assert binary_node.condition == BinaryPredicate(
        Predicate(Ref("has_more"), "==", True),
        "&",
        Predicate(StateRead("retry_count"), "<", 3),
    )
    assert state_node.condition == StateRead("has_more")


def test_until_is_a_frozen_dataclass_shape():
    """Until stores its condition and steps immutably."""

    node = Until(condition="sync_complete", steps=(SideEffect(wait),))

    assert node.condition == "sync_complete"
    assert node.steps == (SideEffect(wait),)

    with pytest.raises(FrozenInstanceError):
        node.steps = ()


def test_until_accepts_same_condition_forms_as_loop():
    """Until accepts the same documented condition forms as Loop."""

    assert Until(condition="sync_complete", steps=(SideEffect(wait),)).condition == "sync_complete"
    assert Until(condition=StateRead("sync_complete"), steps=(SideEffect(wait),)).condition == StateRead(
        "sync_complete"
    )
    assert Until(condition=Ref("count") > 0, steps=(SideEffect(wait),)).condition == Predicate(
        Ref("count"),
        ">",
        0,
    )


def test_repeat_is_a_frozen_dataclass_shape():
    """Repeat stores its count and steps immutably."""

    node = Repeat(count=3, steps=(SideEffect(ping),))

    assert node.count == 3
    assert node.steps == (SideEffect(ping),)

    with pytest.raises(FrozenInstanceError):
        node.count = 4


def test_repeat_stores_count_as_is():
    """Repeat preserves literal, string, and callable counts unchanged."""

    literal_node = Repeat(count=3, steps=(SideEffect(ping),))
    string_node = Repeat(count="config.max_retries", steps=(SideEffect(ping),))
    callable_node = Repeat(count=compute_batch_count, steps=(SideEffect(ping),))

    assert literal_node.count == 3
    assert string_node.count == "config.max_retries"
    assert callable_node.count is compute_batch_count
