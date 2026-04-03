from pipio import let, loop, ref, repeat, state, until
from pipio.nodes.core import Binding, Loop, Repeat, SideEffect, Until


def fetch():
    """Fetch one batch for control-flow examples."""

    return None


def process():
    """Process one fetched batch."""

    return None


def check():
    """Check whether a condition changed."""

    return None


def wait():
    """Wait once inside an until block."""

    return None


def ping():
    """Emit one repeated side effect."""

    return None


def compute_batch_count():
    """Compute a repeat count dynamically."""

    return None


def test_loop_with_string_condition_returns_loop_node():
    """loop() stores a string condition unchanged."""

    node = loop("has_more", [let(batch=fetch), let(_=process), let(has_more=check)])

    assert node == Loop(
        condition="has_more",
        steps=(
            Binding(name="batch", fn=fetch),
            SideEffect(fn=process),
            Binding(name="has_more", fn=check),
        ),
    )


def test_loop_accepts_state_read_and_predicate_conditions():
    """loop() accepts StateRead and Predicate conditions from the reference."""

    assert loop(state("has_more"), [let(_=process)]) == Loop(
        condition=state("has_more"),
        steps=(SideEffect(fn=process),),
    )
    assert loop(ref("count") > 0, [let(_=process)]) == Loop(
        condition=ref("count") > 0,
        steps=(SideEffect(fn=process),),
    )


def test_until_with_string_and_state_conditions_returns_until_node():
    """until() stores the documented condition forms unchanged."""

    assert until("sync_complete", [let(_=wait), let(sync_complete=check)]) == Until(
        condition="sync_complete",
        steps=(SideEffect(fn=wait), Binding(name="sync_complete", fn=check)),
    )
    assert until(state("sync_complete"), [let(_=wait)]) == Until(
        condition=state("sync_complete"),
        steps=(SideEffect(fn=wait),),
    )


def test_repeat_accepts_literal_string_and_callable_counts():
    """repeat() preserves the documented count variants."""

    assert repeat(3, [let(_=ping)]) == Repeat(
        count=3,
        steps=(SideEffect(fn=ping),),
    )
    assert repeat("config.max_retries", [let(_=ping)]) == Repeat(
        count="config.max_retries",
        steps=(SideEffect(fn=ping),),
    )
    assert repeat(compute_batch_count, [let(_=ping)]) == Repeat(
        count=compute_batch_count,
        steps=(SideEffect(fn=ping),),
    )


def test_control_flow_primitives_normalize_step_lists_to_tuples():
    """loop(), until(), and repeat() store their step blocks as tuples."""

    assert loop("has_more", [let(_=process), let(_=wait)]).steps == (
        SideEffect(fn=process),
        SideEffect(fn=wait),
    )
    assert until("done", [let(_=wait), let(_=process)]).steps == (
        SideEffect(fn=wait),
        SideEffect(fn=process),
    )
    assert repeat(2, [let(_=ping), let(_=wait)]).steps == (
        SideEffect(fn=ping),
        SideEffect(fn=wait),
    )
