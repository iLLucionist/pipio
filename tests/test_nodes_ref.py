from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import Mutate
from pipio.nodes.ref import BinaryPredicate, Predicate, Ref, RefSet, StateRead


def identity():
    return True


def test_ref_starts_with_name_and_empty_path():
    """Ref starts at the named binding root."""

    ref_node = Ref("config")

    assert ref_node.name == "config"
    assert ref_node.path == ()


def test_ref_exposes_only_documented_dataclass_fields():
    """Ref keeps the public field shape from the spec."""

    assert tuple(Ref.__dataclass_fields__) == ("name", "path")


def test_ref_attribute_and_item_access_build_paths_in_order():
    """Ref chaining appends path segments in order."""

    ref_node = Ref("config").flags["send_alerts"][0]

    assert ref_node == Ref("config", ("flags", "send_alerts", 0))


def test_ref_private_attribute_access_raises_attribute_error():
    """Private-looking ref attributes are not part of the path DSL."""

    ref_node = Ref("config")

    with pytest.raises(AttributeError):
        _ = ref_node._hidden


@pytest.mark.parametrize(
    ("operator", "expected_op"),
    [
        (lambda node: node == "active", "=="),
        (lambda node: node != "active", "!="),
        (lambda node: node < 5, "<"),
        (lambda node: node <= 5, "<="),
        (lambda node: node > 5, ">"),
        (lambda node: node >= 5, ">="),
    ],
)
def test_ref_comparisons_produce_predicates(operator, expected_op):
    """Ref comparisons build Predicate nodes."""

    predicate = operator(Ref("status"))

    assert isinstance(predicate, Predicate)
    assert predicate.ref == Ref("status")
    assert predicate.op == expected_op


def test_ref_comparison_keeps_the_compared_value():
    """Ref comparisons preserve the right-hand value."""

    predicate = Ref("status") == "active"

    assert predicate.value == "active"


def test_ref_can_combine_directly_with_another_ref():
    """Ref supports the direct combinator form shown in the reference."""

    combined = Ref("x") & Ref("y")
    alternate = Ref("x") | Ref("y")

    assert combined == BinaryPredicate(Ref("x"), "&", Ref("y"))
    assert alternate == BinaryPredicate(Ref("x"), "|", Ref("y"))


def test_ref_boolean_combinators_produce_binary_predicates():
    """Ref predicates combine into binary predicates."""

    left = Ref("record_count") > 0
    right = Ref("status") == "active"
    combined = left & right

    assert isinstance(combined, BinaryPredicate)
    assert combined.left == left
    assert combined.op == "&"
    assert combined.right == right


def test_binary_predicate_can_chain_with_or():
    """Binary predicates keep chaining without collapsing."""

    combined = ((Ref("x") > 0) & (Ref("y") == 1)) | (Ref("mode") == "full")

    assert isinstance(combined, BinaryPredicate)
    assert combined.op == "|"


def test_ref_hash_uses_name_and_path():
    """Ref hashing follows its structural identity."""

    assert hash(Ref("config", ("flags",))) == hash(("config", ("flags",)))


def test_ref_set_returns_mutate_node():
    """Ref.set turns a read path into a mutate step."""

    step = Ref("entity").status.set(identity)

    assert step == Mutate(target=Ref("entity", ("status",)), fn=identity)


def test_ref_item_set_returns_refset_node():
    """Ref.set after item access produces the index-write node."""

    step = Ref("config")["active"].set(identity)

    assert step == RefSet(target=Ref("config", ("active",)), fn=identity)


def test_refset_is_a_frozen_dataclass_shape():
    """RefSet keeps its target and stays immutable."""

    node = RefSet(target=Ref("config", ("active",)), fn=identity)

    assert node.target == Ref("config", ("active",))
    assert node.fn is identity

    with pytest.raises(FrozenInstanceError):
        node.target = Ref("other")


def test_predicate_hash_excludes_unhashable_value():
    """Predicate hashing ignores values that may not hash."""

    predicate = Predicate(Ref("config"), "==", {"a": 1})

    assert hash(predicate) == hash((Ref("config"), "=="))


def test_state_read_starts_with_key_and_empty_path():
    """StateRead starts at the named state key."""

    state_node = StateRead("pending_items")

    assert state_node.key == "pending_items"
    assert state_node.path == ()


def test_state_read_exposes_only_documented_dataclass_fields():
    """StateRead keeps the public field shape from the spec."""

    assert tuple(StateRead.__dataclass_fields__) == ("key", "path")


def test_state_read_attribute_and_index_access_build_paths():
    """StateRead chaining mirrors ref-style path building."""

    state_node = StateRead("pending_items").items[0]

    assert state_node == StateRead("pending_items", ("items", 0))


def test_state_read_private_attribute_access_raises_attribute_error():
    """Private-looking state attributes are blocked."""

    state_node = StateRead("pending_items")

    with pytest.raises(AttributeError):
        _ = state_node._hidden


def test_state_read_comparison_and_boolean_combinators_match_reference_examples():
    """StateRead supports the documented predicate forms."""

    predicate = state_node = StateRead("error_count") > 0
    combined = predicate & (StateRead("is_active") == True)

    assert isinstance(state_node, Predicate)
    assert isinstance(combined, BinaryPredicate)
    assert state_node.ref == StateRead("error_count")
    assert state_node.op == ">"
    assert state_node.value == 0


@pytest.mark.parametrize(
    ("operator", "expected_op"),
    [
        (lambda node: node == "active", "=="),
        (lambda node: node != "active", "!="),
        (lambda node: node < 5, "<"),
        (lambda node: node <= 5, "<="),
        (lambda node: node > 5, ">"),
        (lambda node: node >= 5, ">="),
    ],
)
def test_state_read_supports_all_documented_comparison_operators(operator, expected_op):
    """StateRead implements the full comparison surface."""

    predicate = operator(StateRead("status"))

    assert isinstance(predicate, Predicate)
    assert predicate.ref == StateRead("status")
    assert predicate.op == expected_op


def test_state_read_can_combine_directly_with_another_state_read():
    """StateRead supports direct boolean combinators."""

    combined = StateRead("x") & StateRead("y")
    alternate = StateRead("x") | StateRead("y")

    assert combined == BinaryPredicate(StateRead("x"), "&", StateRead("y"))
    assert alternate == BinaryPredicate(StateRead("x"), "|", StateRead("y"))


def test_state_read_has_no_set_method():
    """StateRead stays read-only in expressions."""

    state_node = StateRead("pending_items")

    with pytest.raises(AttributeError):
        _ = state_node.set


def test_state_read_hash_uses_key_and_path():
    """StateRead hashing follows its structural identity."""

    assert hash(StateRead("pending_items", (0,))) == hash(("pending_items", (0,)))
