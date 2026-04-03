from dataclasses import FrozenInstanceError

import pytest

from pipio.nodes.core import Result, ResultRead, ResultWrite, Return
from pipio.nodes.ref import Ref, StateRead


def write_enriched():
    """Write one enriched dataset."""

    return None


def test_result_write_is_a_frozen_dataclass_shape():
    """ResultWrite stores its key and source immutably."""

    node = ResultWrite(key="df", source=Ref("enriched_df"))

    assert node.key == "df"
    assert node.source == Ref("enriched_df")

    with pytest.raises(FrozenInstanceError):
        node.key = "count"


def test_result_write_accepts_documented_source_forms():
    """ResultWrite accepts string, Ref, StateRead, and callable sources."""

    assert ResultWrite(key="df", source=Ref("enriched_df")).source == Ref("enriched_df")
    assert ResultWrite(key="count", source=StateRead("record_count")).source == StateRead(
        "record_count"
    )
    assert ResultWrite(key="count", source="record_count").source == "record_count"
    assert ResultWrite(key="count", source=write_enriched).source is write_enriched


def test_result_read_is_a_frozen_dataclass_shape():
    """ResultRead stores a result-namespace key immutably."""

    node = ResultRead(key="record_count")

    assert node.key == "record_count"

    with pytest.raises(FrozenInstanceError):
        node.key = "df"


def test_result_is_a_frozen_dataclass_shape():
    """Result stores output declarations as a tuple of ResultWrite nodes."""

    node = Result(
        writes=(
            ResultWrite("df", Ref("enriched_df")),
            ResultWrite("count", Ref("record_count")),
        )
    )

    assert node.writes == (
        ResultWrite("df", Ref("enriched_df")),
        ResultWrite("count", Ref("record_count")),
    )

    with pytest.raises(FrozenInstanceError):
        node.writes = ()


def test_return_is_a_frozen_dataclass_shape():
    """Return stores an optional outputs payload immutably."""

    empty = Return()
    named = Return(outputs=("df", "count"))
    custom = Return(outputs=({"out": "enriched_df"},))

    assert empty.outputs is None
    assert named.outputs == ("df", "count")
    assert custom.outputs == ({"out": "enriched_df"},)

    with pytest.raises(FrozenInstanceError):
        named.outputs = None
