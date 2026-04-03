import pytest

from pipio import skip_if, throw, when
from pipio.errors import NonRecoverableError, NotFoundError, PipelineError
from pipio.nodes.core import Binding, SkipIf, Throw, When, WhenClause
from pipio.nodes.ref import Ref


def full_load():
    return "full"


def delta_load():
    return "delta"


def noop():
    return None


def process():
    return None


def test_when_single_condition_with_list_steps_returns_when():
    """when() wraps a single condition and list of steps into a When."""

    node = when("initial_load", [Binding("df", full_load)])

    assert node == When(
        conditions=(WhenClause("initial_load", (Binding("df", full_load),)),),
        otherwise=None,
    )


def test_when_single_condition_with_otherwise_normalizes_lists_to_tuples():
    """when() stores both branch and otherwise steps as tuples."""

    node = when("initial_load", [Binding("df", full_load)], otherwise=[Binding("df", delta_load)])

    assert node == When(
        conditions=(WhenClause("initial_load", (Binding("df", full_load),)),),
        otherwise=(Binding("df", delta_load),),
    )


def test_when_single_condition_accepts_predicates_and_single_callable_steps():
    """when() supports predicate conditions and transform-style single steps."""

    node = when(Ref("record_count") > 0, noop)

    assert node == When(
        conditions=(WhenClause(Ref("record_count") > 0, (noop,)),),
        otherwise=None,
    )


def test_when_accepts_binary_predicate_conditions():
    """when() accepts combined predicate conditions from the reference."""

    condition = (Ref("is_active") == True) & (Ref("has_records") == True)
    node = when(condition, [process])

    assert node == When(
        conditions=(WhenClause(condition, (process,)),),
        otherwise=None,
    )


def test_when_multi_condition_first_match_form_builds_multiple_clauses():
    """when() supports the tuple-pair multi-condition form."""

    node = when(
        (Ref("mode") == "full", [Binding("df", full_load)]),
        (Ref("mode") == "delta", [Binding("df", delta_load)]),
        otherwise=[Binding("df", noop)],
    )

    assert node == When(
        conditions=(
            WhenClause(Ref("mode") == "full", (Binding("df", full_load),)),
            WhenClause(Ref("mode") == "delta", (Binding("df", delta_load),)),
        ),
        otherwise=(Binding("df", noop),),
    )


def test_when_multi_condition_accepts_exception_class_conditions():
    """when() accepts exception-type conditions for attempt routing."""

    error = PipelineError("unrecoverable: {entity}")
    node = when(
        (NotFoundError, [Binding("df", delta_load)]),
        (NonRecoverableError, [throw(error)]),
    )

    assert node.conditions[0] == WhenClause(NotFoundError, (Binding("df", delta_load),))
    assert node.conditions[1].condition is NonRecoverableError
    assert len(node.conditions[1].steps) == 1
    assert isinstance(node.conditions[1].steps[0], Throw)
    assert node.conditions[1].steps[0].error is error
    assert node.otherwise is None


def test_skip_if_single_step_returns_skip_node():
    """skip_if() stores a single step directly."""

    node = skip_if("config.skip_validation", process)

    assert node == SkipIf(condition="config.skip_validation", step=process)


def test_skip_if_list_steps_normalizes_to_tuple():
    """skip_if() stores step blocks as tuples."""

    node = skip_if("dry_run", [Binding("df", full_load), process])

    assert node == SkipIf(
        condition="dry_run",
        step=(Binding("df", full_load), process),
    )


def test_throw_accepts_exception_instances_and_classes():
    """throw() stores either an exception instance or class."""

    error = PipelineError("boom")

    instance_node = throw(error)
    class_node = throw(PipelineError)

    assert isinstance(instance_node, Throw)
    assert instance_node.error is error
    assert class_node == Throw(PipelineError)
