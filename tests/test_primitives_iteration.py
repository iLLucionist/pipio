from pipio import each, i, item, ref, state
from pipio.nodes.core import CurrentIndex, CurrentItem, Each
from pipio.nodes.ref import Ref


def step():
    return None


def test_each_with_string_source_returns_each_node():
    """each() turns a named source into an Each node."""

    node = each("pages", [step])

    assert node == Each(source="pages", steps=(step,))


def test_each_with_ref_and_state_sources_returns_each_node():
    """each() accepts ref() and state() sources from the reference."""

    assert each(ref("config").entities, [step]) == Each(
        source=Ref("config", ("entities",)), steps=(step,)
    )
    assert each(state("pending_items"), [step]) == Each(
        source=state("pending_items"), steps=(step,)
    )


def test_each_normalizes_step_lists_to_tuples():
    """each() stores steps as tuples."""

    node = each("pages", [step, step])

    assert node.steps == (step, step)


def test_item_returns_current_item():
    """item() returns the current-item marker node."""

    assert item() == CurrentItem()


def test_item_attribute_access_matches_reference_examples():
    """item().attr builds the __item__ sentinel ref paths."""

    assert item().source == Ref("__item__", ("source",))
    assert item().target == Ref("__item__", ("target",))


def test_i_returns_current_index():
    """i() returns the current-index marker node."""

    assert i() == CurrentIndex()
