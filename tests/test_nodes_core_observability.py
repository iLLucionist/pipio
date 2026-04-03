from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import Binding, Log, Measure


def fetch_all():
    """Fetch all pages for an observability example."""

    return None


def parse():
    """Parse fetched pages into a dataframe."""

    return None


def enrich():
    """Enrich a dataframe for a nested measure example."""

    return None


def test_log_is_a_frozen_dataclass_shape():
    """Log stores its template and level immutably."""

    node = Log(template="Starting {config.entity}", level="INFO")

    assert node.template == "Starting {config.entity}"
    assert node.level == "INFO"

    with pytest.raises(FrozenInstanceError):
        node.level = "WARNING"


def test_log_stores_templates_raw_and_defaults_to_info():
    """Log keeps placeholder templates raw and defaults level to INFO."""

    node = Log(template="large batch — {df.count} rows")

    assert node.template == "large batch — {df.count} rows"
    assert node.level == "INFO"


def test_measure_is_a_frozen_dataclass_shape():
    """Measure stores its label and steps immutably."""

    node = Measure(
        label="fetch",
        steps=(Binding(name="pages", fn=fetch_all), Binding(name="df", fn=parse)),
    )

    assert node.label == "fetch"
    assert node.steps == (
        Binding(name="pages", fn=fetch_all),
        Binding(name="df", fn=parse),
    )

    with pytest.raises(FrozenInstanceError):
        node.label = "parse"


def test_measure_can_nest_other_measure_nodes():
    """Measure stores nested Measure blocks unchanged."""

    node = Measure(
        label="pipeline",
        steps=(
            Measure(label="fetch", steps=(Binding(name="pages", fn=fetch_all),)),
            Measure(label="enrich", steps=(Binding(name="enriched", fn=enrich),)),
        ),
    )

    assert node == Measure(
        label="pipeline",
        steps=(
            Measure(label="fetch", steps=(Binding(name="pages", fn=fetch_all),)),
            Measure(label="enrich", steps=(Binding(name="enriched", fn=enrich),)),
        ),
    )
