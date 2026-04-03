from pipio import ref, state
from pipio.nodes.ref import BinaryPredicate, Predicate, Ref, RefSet, StateRead


def activate():
    return True


def test_ref_constructor_returns_root_ref():
    """ref() creates a root Ref node."""

    node = ref("config")

    assert node.name == "config"
    assert node.path == ()


def test_ref_reference_examples_build_documented_shapes():
    """ref() examples from the reference build the documented nodes."""

    assert ref("config") == Ref("config", ())
    assert ref("config").entity == Ref("config", ("entity",))
    assert ref("pages")[0] == Ref("pages", (0,))
    assert (ref("count") > 0) == Predicate(Ref("count"), ">", 0)
    assert (ref("x") & ref("y")) == BinaryPredicate(Ref("x"), "&", Ref("y"))
    assert ref("config")["active"].set(activate) == RefSet(
        target=Ref("config", ("active",)),
        fn=activate,
    )


def test_state_constructor_returns_root_state_read():
    """state() creates a root StateRead node."""

    node = state("pending_items")

    assert node == StateRead("pending_items", ())


def test_state_reference_examples_build_documented_shapes():
    """state() examples from the reference build the documented nodes."""

    assert state("key") == StateRead("key", ())
    assert state("key").attr == StateRead("key", ("attr",))
    assert state("pending_items")[0] == StateRead("pending_items", (0,))
    assert (state("key") > 0).op == ">"
    assert ((state("x") > 0) & (state("y") > 0)).op == "&"
