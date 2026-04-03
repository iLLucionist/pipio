from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import CurrentIndex, CurrentItem, Each
from pipio.nodes.ref import Ref, StateRead


def step():
    return None


def test_each_is_a_frozen_dataclass_shape():
    """Each stores its source and steps immutably."""

    node = Each(source="pages", steps=(step,))

    assert node.source == "pages"
    assert node.steps == (step,)

    with pytest.raises(FrozenInstanceError):
        node.source = "other"


def test_each_accepts_ref_and_state_read_sources():
    """Each accepts the documented non-string source forms."""

    assert Each(source=Ref("config", ("entities",)), steps=(step,)).source == Ref(
        "config", ("entities",)
    )
    assert Each(source=StateRead("pending_items"), steps=(step,)).source == StateRead(
        "pending_items"
    )


def test_current_item_is_a_frozen_zero_field_dataclass():
    """CurrentItem carries no stored state of its own."""

    node = CurrentItem()

    assert node.__dataclass_fields__ == {}

    with pytest.raises(FrozenInstanceError):
        node.extra = "x"


def test_current_item_attribute_access_builds_item_sentinel_refs():
    """CurrentItem attributes become __item__ ref paths."""

    assert CurrentItem().source == Ref("__item__", ("source",))
    assert CurrentItem().target == Ref("__item__", ("target",))


def test_current_item_blocks_private_attributes():
    """CurrentItem rejects private-looking attributes."""

    with pytest.raises(AttributeError):
        _ = CurrentItem()._hidden


def test_current_index_is_a_frozen_zero_field_dataclass():
    """CurrentIndex carries no stored state of its own."""

    node = CurrentIndex()

    assert node.__dataclass_fields__ == {}

    with pytest.raises(FrozenInstanceError):
        node.extra = "x"


def test_current_index_has_no_attribute_dsl():
    """CurrentIndex stays scalar and exposes no attribute path DSL."""

    with pytest.raises(AttributeError):
        _ = CurrentIndex().page
