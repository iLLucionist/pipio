from pipio import call, each, item, transform, when
from pipio.nodes.core import BoundFn, Each, CurrentItem, Transform, When, WhenClause
from pipio.nodes.ref import Ref


def join_lookups():
    return None


def add_audit_metadata():
    return None


def decode_picklist():
    return None


def decode():
    return None


def rename_column():
    return None


def expand():
    return None


def load_primary_df():
    return None


def test_transform_with_string_source_returns_transform_node():
    """transform() stores a binding-name source unchanged."""

    node = transform("raw_df", join_lookups, add_audit_metadata)

    assert node == Transform(source="raw_df", steps=(join_lookups, add_audit_metadata))


def test_transform_with_callable_source_returns_transform_node():
    """transform() stores a callable source unchanged."""

    node = transform(load_primary_df, join_lookups)

    assert node == Transform(source=load_primary_df, steps=(join_lookups,))


def test_transform_keeps_mixed_step_variants_in_order():
    """transform() preserves callable, BoundFn, Each, and When steps."""

    node = transform(
        "raw_df",
        join_lookups,
        call(decode_picklist, column_name="statecode"),
        each("picklist_columns", [call(decode, column_name=item())]),
        when("expand_dims", expand),
    )

    assert node == Transform(
        source="raw_df",
        steps=(
            join_lookups,
            BoundFn(fn=decode_picklist, kwargs=(("column_name", "statecode"),)),
            Each(
                source="picklist_columns",
                steps=(BoundFn(fn=decode, kwargs=(("column_name", CurrentItem()),)),),
            ),
            When(conditions=(WhenClause("expand_dims", (expand,)),)),
        ),
    )


def test_call_returns_bound_fn_with_plain_keyword_values():
    """call() wraps plain fixed keyword arguments in a BoundFn."""

    node = call(decode_picklist, column_name="statecode")

    assert node == BoundFn(fn=decode_picklist, kwargs=(("column_name", "statecode"),))


def test_call_returns_bound_fn_with_current_item_keyword_values():
    """call() keeps CurrentItem values in its fixed kwargs."""

    node = call(decode_picklist, column_name=item())

    assert node == BoundFn(fn=decode_picklist, kwargs=(("column_name", CurrentItem()),))


def test_call_returns_bound_fn_with_item_attr_ref_kwargs():
    """call() keeps item().attr refs in its fixed kwargs."""

    node = call(rename_column, from_=item().source, to=item().target)

    assert node == BoundFn(
        fn=rename_column,
        kwargs=(
            ("from_", Ref("__item__", ("source",))),
            ("to", Ref("__item__", ("target",))),
        ),
    )


def test_call_sorts_kwargs_for_stable_storage():
    """call() sorts keyword pairs by key before storing them."""

    node = call(rename_column, z="last", a="first", m="middle")

    assert node.kwargs == (("a", "first"), ("m", "middle"), ("z", "last"))
