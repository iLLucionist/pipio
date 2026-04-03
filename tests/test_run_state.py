import pytest

from pipio.run import FrozenState, State


def test_frozen_state_reads_attributes_and_keys_from_a_copy():
    """FrozenState reads from its copied snapshot data."""

    source = {"count": 3, "name": "raw"}
    frozen = FrozenState(source)
    source["count"] = 99

    assert frozen.count == 3
    assert frozen["name"] == "raw"


def test_frozen_state_rejects_writes_and_missing_keys_as_attributes():
    """FrozenState stays immutable and raises clean attribute errors."""

    frozen = FrozenState({"count": 3})

    with pytest.raises(AttributeError, match="FrozenState is immutable"):
        frozen.count = 4
    with pytest.raises(AttributeError, match="missing"):
        _ = frozen.missing


def test_state_reads_and_writes_by_attribute_and_key():
    """State supports attribute and method-style access."""

    state = State()
    state.count = 3
    state.set("name", "raw")

    assert state.count == 3
    assert state.get("name") == "raw"
    assert state.get("missing", "fallback") == "fallback"


def test_state_missing_private_attributes_are_guarded():
    """State rejects private-name lookups it does not explicitly own."""

    state = State()

    with pytest.raises(AttributeError, match="_missing"):
        _ = state._missing


def test_state_update_append_increment_and_snapshot_follow_spec():
    """State mutators and snapshot follow the documented shallow-copy behavior."""

    state = State()
    state.update("count", lambda current: (current or 0) + 2)
    state.append("errors", "first")
    state.append("errors", "second")
    state.increment("count")
    snapshot = state.snapshot()
    state.increment("count", 10)
    state.append("errors", "third")

    assert state.count == 13
    assert snapshot.count == 3
    assert snapshot.errors == ["first", "second", "third"]
    assert isinstance(snapshot, FrozenState)
