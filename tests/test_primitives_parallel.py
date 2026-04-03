from pipio import let, parallel
from pipio.fault import Continue, Halt
from pipio.nodes.core import Binding, Parallel, SideEffect


def fetch_entity_schema():
    """Fetch one entity schema."""

    return None


def fetch_picklist_schema():
    """Fetch one picklist schema."""

    return None


def fetch_emissions():
    """Fetch one emissions dataset."""

    return None


def fetch_facilities():
    """Fetch one facilities dataset."""

    return None


def write_emissions():
    """Write one emissions dataset."""

    return None


def write_facilities():
    """Write one facilities dataset."""

    return None


def record_entity_result():
    """Record one branch result."""

    return None


def test_parallel_normalizes_each_branch_to_a_tuple():
    """parallel() converts branch lists into branch tuples."""

    node = parallel(
        [let(entity_schema=fetch_entity_schema)],
        [let(picklist_schema=fetch_picklist_schema)],
    )

    assert node == Parallel(
        branches=(
            (Binding(name="entity_schema", fn=fetch_entity_schema),),
            (Binding(name="picklist_schema", fn=fetch_picklist_schema),),
        ),
        on_error=Halt,
    )


def test_parallel_accepts_continue_as_fault_policy():
    """parallel() stores Continue when requested."""

    node = parallel(
        [let(df=fetch_emissions), let(count=write_emissions), let(_=record_entity_result)],
        [let(df=fetch_facilities), let(count=write_facilities), let(_=record_entity_result)],
        on_error=Continue,
    )

    assert node == Parallel(
        branches=(
            (
                Binding(name="df", fn=fetch_emissions),
                Binding(name="count", fn=write_emissions),
                SideEffect(fn=record_entity_result),
            ),
            (
                Binding(name="df", fn=fetch_facilities),
                Binding(name="count", fn=write_facilities),
                SideEffect(fn=record_entity_result),
            ),
        ),
        on_error=Continue,
    )


def test_parallel_defaults_to_halt():
    """parallel() defaults to Halt when no policy is passed."""

    assert parallel([let(entity_schema=fetch_entity_schema)]).on_error is Halt
