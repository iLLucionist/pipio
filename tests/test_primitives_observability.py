from pipio import error, let, log, measure, transform, warn
from pipio.nodes.core import Binding, Log, Measure


def fetch_all():
    """Fetch all pages for an observability example."""

    return None


def parse():
    """Parse fetched pages into a dataframe."""

    return None


def fetch():
    """Fetch one raw dataframe."""

    return None


def enrich():
    """Enrich one dataframe."""

    return None


def join_lookups():
    """Join lookup data inside a transform chain."""

    return None


def add_audit_metadata():
    """Add audit metadata inside a transform chain."""

    return None


def test_log_warn_and_error_map_to_expected_levels():
    """log(), warn(), and error() map to INFO, WARNING, and ERROR."""

    assert log("Starting {config.entity}") == Log(
        template="Starting {config.entity}",
        level="INFO",
    )
    assert warn("large batch — {df.count} rows") == Log(
        template="large batch — {df.count} rows",
        level="WARNING",
    )
    assert error("failed: {entity}") == Log(
        template="failed: {entity}",
        level="ERROR",
    )


def test_observability_primitives_store_templates_raw():
    """Observability primitives keep placeholder templates unchanged."""

    assert log("message with {binding} and {other.attr}").template == "message with {binding} and {other.attr}"


def test_measure_normalizes_step_lists_to_tuples():
    """measure() stores its step block as a tuple."""

    node = measure("fetch", [let(pages=fetch_all), let(df=parse)])

    assert node == Measure(
        label="fetch",
        steps=(
            Binding(name="pages", fn=fetch_all),
            Binding(name="df", fn=parse),
        ),
    )


def test_measure_accepts_nested_measure_blocks():
    """measure() can wrap other Measure nodes."""

    node = measure("pipeline", [
        measure("fetch", [let(df=fetch)]),
        measure("enrich", [let(enriched_df=transform("raw_df", join_lookups, add_audit_metadata))]),
    ])

    assert node == Measure(
        label="pipeline",
        steps=(
            Measure(label="fetch", steps=(Binding(name="df", fn=fetch),)),
            Measure(
                label="enrich",
                steps=(
                    Binding(
                        name="enriched_df",
                        fn=transform("raw_df", join_lookups, add_audit_metadata),
                    ),
                ),
            ),
        ),
    )
