from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import BoundFn, Each, SideEffect, Transform, When, WhenClause
from pipio.nodes.ref import Ref


def join_lookups():
    return None


def add_audit_metadata():
    return None


def decode_picklist():
    return None


def expand():
    return None


def load_primary_df():
    return None


def test_bound_fn_is_a_frozen_dataclass_shape():
    """BoundFn stores a function and sorted keyword pairs immutably."""

    node = BoundFn(fn=decode_picklist, kwargs=(("column_name", "statecode"),))

    assert node.fn is decode_picklist
    assert node.kwargs == (("column_name", "statecode"),)

    with pytest.raises(FrozenInstanceError):
        node.fn = join_lookups


def test_bound_fn_accepts_current_item_and_item_attr_kwargs():
    """BoundFn stores iteration markers exactly as provided."""

    node = BoundFn(
        fn=decode_picklist,
        kwargs=(
            ("column_name", Ref("__item__", ("source",))),
            ("target", Ref("__item__", ("target",))),
        ),
    )

    assert node.kwargs == (
        ("column_name", Ref("__item__", ("source",))),
        ("target", Ref("__item__", ("target",))),
    )


def test_transform_is_a_frozen_dataclass_shape():
    """Transform stores its source and step chain immutably."""

    node = Transform(source="raw_df", steps=(join_lookups, add_audit_metadata))

    assert node.source == "raw_df"
    assert node.steps == (join_lookups, add_audit_metadata)

    with pytest.raises(FrozenInstanceError):
        node.steps = ()


def test_transform_accepts_callable_sources():
    """Transform accepts a callable as the chain source."""

    assert Transform(source=load_primary_df, steps=(join_lookups,)).source is load_primary_df


def test_transform_accepts_bound_fn_each_and_when_steps():
    """Transform stores the documented mixed step variants."""

    node = Transform(
        source="raw_df",
        steps=(
            join_lookups,
            BoundFn(fn=decode_picklist, kwargs=(("column_name", "statecode"),)),
            Each(source="picklist_columns", steps=(decode_picklist,)),
            When(
                conditions=(
                    WhenClause("expand_dims", (SideEffect(expand),)),
                ),
            ),
        ),
    )

    assert node.steps[0] is join_lookups
    assert node.steps[1] == BoundFn(
        fn=decode_picklist,
        kwargs=(("column_name", "statecode"),),
    )
    assert node.steps[2] == Each(source="picklist_columns", steps=(decode_picklist,))
    assert node.steps[3] == When(
        conditions=(WhenClause("expand_dims", (SideEffect(expand),)),),
    )
