from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import Binding, BindingBlock, Mutate, SideEffect
from pipio.nodes.ref import Ref


def load():
    return 1


def write():
    return None


def test_binding_is_a_frozen_dataclass_shape():
    """Binding stores its name and function immutably."""

    node = Binding(name="df", fn=load)

    assert node.name == "df"
    assert node.fn is load

    with pytest.raises(FrozenInstanceError):
        node.name = "other"


def test_binding_and_mutate_expose_only_documented_dataclass_fields():
    """Binding-layer nodes keep the documented public field shapes."""

    assert tuple(Binding.__dataclass_fields__) == ("name", "fn")
    assert tuple(BindingBlock.__dataclass_fields__) == ("bindings",)
    assert tuple(SideEffect.__dataclass_fields__) == ("fn",)
    assert tuple(Mutate.__dataclass_fields__) == ("target", "fn")


def test_binding_block_preserves_insertion_order():
    """BindingBlock keeps bindings in declaration order."""

    first = Binding("config", load)
    second = Binding("df", load)
    block = BindingBlock(bindings=(first, second))

    assert block.bindings == (first, second)
    assert [binding.name for binding in block.bindings] == ["config", "df"]


def test_side_effect_is_a_frozen_dataclass_shape():
    """SideEffect stores a function and no binding name."""

    node = SideEffect(fn=write)

    assert node.fn is write

    with pytest.raises(FrozenInstanceError):
        node.fn = load


def test_mutate_stores_exact_ref_target_and_fn():
    """Mutate holds the exact path it will write through."""

    node = Mutate(target=Ref("entity", ("display_name",)), fn=load)

    assert node.target == Ref("entity", ("display_name",))
    assert node.fn is load

    with pytest.raises(FrozenInstanceError):
        node.target = Ref("entity")
