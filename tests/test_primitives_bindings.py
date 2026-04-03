import pytest

from pipio import let, mutate, ref
from pipio.nodes.core import Binding, BindingBlock, Mutate, SideEffect


def load():
    return 1


def write():
    return None


def test_let_single_binding_returns_binding():
    """let() with one name returns a Binding."""

    node = let(df=load)

    assert node == Binding(name="df", fn=load)


def test_let_side_effect_binding_returns_side_effect():
    """let(_=...) marks a side-effect-only step."""

    node = let(_=write)

    assert node == SideEffect(fn=write)


def test_let_multiple_bindings_return_ordered_binding_block():
    """let() with several names returns an ordered BindingBlock."""

    node = let(config=load, df=write)

    assert node == BindingBlock(
        bindings=(
            Binding(name="config", fn=load),
            Binding(name="df", fn=write),
        )
    )


def test_let_without_arguments_raises_value_error():
    """let() refuses an empty declaration."""

    with pytest.raises(ValueError, match="let\\(\\) requires at least one argument"):
        let()


def test_mutate_returns_mutate_node():
    """mutate() creates a Mutate node."""

    node = mutate(ref("entity").status, load)

    assert node == Mutate(target=ref("entity").status, fn=load)


def test_mutate_supports_index_and_nested_ref_paths():
    """mutate() accepts item and deep attribute paths."""

    assert mutate(ref("entity")["status"], load) == Mutate(
        target=ref("entity")["status"],
        fn=load,
    )
    assert mutate(ref("entity").a.b.c, load) == Mutate(
        target=ref("entity").a.b.c,
        fn=load,
    )


def test_mutate_matches_ref_set_output():
    """mutate() matches the equivalent ref.set form."""

    assert mutate(ref("entity").status, load) == ref("entity").status.set(load)
