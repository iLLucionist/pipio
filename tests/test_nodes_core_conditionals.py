from dataclasses import FrozenInstanceError

import pytest

from pipio.errors import NotFoundError
from pipio.nodes.core import Binding, SkipIf, Throw, When, WhenClause
from pipio.nodes.ref import Ref


def load():
    return 1


def test_when_clause_is_a_frozen_dataclass_shape():
    """WhenClause stores a condition and tuple of steps immutably."""

    node = WhenClause(condition=Ref("mode") == "full", steps=(Binding("df", load),))

    assert node.condition == (Ref("mode") == "full")
    assert node.steps == (Binding("df", load),)

    with pytest.raises(FrozenInstanceError):
        node.steps = ()


def test_when_clause_accepts_exception_type_conditions():
    """WhenClause allows exception classes for attempt routing."""

    node = WhenClause(condition=NotFoundError, steps=(Binding("df", load),))

    assert node.condition is NotFoundError


def test_when_is_a_frozen_dataclass_shape():
    """When stores clauses and an optional otherwise tuple."""

    clause = WhenClause("initial_load", (Binding("df", load),))
    node = When(conditions=(clause,), otherwise=(Binding("df", load),))

    assert node.conditions == (clause,)
    assert node.otherwise == (Binding("df", load),)

    with pytest.raises(FrozenInstanceError):
        node.otherwise = None


def test_skip_if_is_a_frozen_dataclass_shape():
    """SkipIf stores a condition and one step or block."""

    node = SkipIf(condition="dry_run", step=Binding("df", load))

    assert node.condition == "dry_run"
    assert node.step == Binding("df", load)

    with pytest.raises(FrozenInstanceError):
        node.step = None


def test_throw_is_a_frozen_dataclass_shape():
    """Throw stores an error class or instance immutably."""

    error = ValueError("boom")
    node = Throw(error=error)

    assert node.error is error

    with pytest.raises(FrozenInstanceError):
        node.error = ValueError("other")
