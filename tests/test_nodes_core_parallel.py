from dataclasses import FrozenInstanceError

import pytest

from pipio.fault import Continue, Halt
from pipio.nodes.core import Binding, Parallel, SideEffect


def fetch_entity_schema():
    """Fetch one entity schema."""

    return None


def fetch_picklist_schema():
    """Fetch one picklist schema."""

    return None


def record_entity_result():
    """Record one branch result."""

    return None


def test_parallel_is_a_frozen_dataclass_shape():
    """Parallel stores branches and on_error immutably."""

    node = Parallel(
        branches=((Binding("entity_schema", fetch_entity_schema),),),
        on_error=Halt,
    )

    assert node.branches == ((Binding("entity_schema", fetch_entity_schema),),)
    assert node.on_error is Halt

    with pytest.raises(FrozenInstanceError):
        node.on_error = Continue


def test_parallel_stores_branch_tuples():
    """Parallel keeps each branch as its own tuple."""

    node = Parallel(
        branches=(
            (Binding("entity_schema", fetch_entity_schema),),
            (Binding("picklist_schema", fetch_picklist_schema), SideEffect(record_entity_result)),
        ),
        on_error=Halt,
    )

    assert node.branches == (
        (Binding("entity_schema", fetch_entity_schema),),
        (Binding("picklist_schema", fetch_picklist_schema), SideEffect(record_entity_result)),
    )


def test_parallel_accepts_halt_and_continue_policies():
    """Parallel stores either Halt or Continue as its fault policy."""

    assert Parallel(branches=(), on_error=Halt).on_error is Halt
    assert Parallel(branches=(), on_error=Continue).on_error is Continue
