import pytest

from pipio import ref, result, return_, state
from pipio.nodes.core import Result, ResultRead, ResultWrite, Return


def write_enriched():
    """Write one enriched dataset."""

    return None


def test_result_single_string_reads_from_result_namespace():
    """result('x') returns ResultRead rather than a write declaration."""

    assert result("x") == ResultRead(key="x")


def test_result_explicit_key_and_source_forms_return_result():
    """result('key', source) supports Ref, StateRead, string, and callable sources."""

    assert result("key", ref("x")) == Result(writes=(ResultWrite("key", ref("x")),))
    assert result("key", state("x")) == Result(writes=(ResultWrite("key", state("x")),))
    assert result("key", "binding_name") == Result(
        writes=(ResultWrite("key", "binding_name"),)
    )
    assert result("key", write_enriched) == Result(
        writes=(ResultWrite("key", write_enriched),)
    )


def test_result_single_ref_and_state_read_infer_keys():
    """result(ref(...)) and result(state(...)) infer output keys from the source."""

    assert result(ref("enriched_df")) == Result(
        writes=(ResultWrite("enriched_df", ref("enriched_df")),)
    )
    assert result(state("entity_results")) == Result(
        writes=(ResultWrite("entity_results", state("entity_results")),)
    )


def test_result_dict_and_tuple_pair_forms_support_multiple_outputs():
    """result() accepts the documented dict and tuple-pair multi-output forms."""

    assert result({"df": "enriched_df", "count": "record_count"}) == Result(
        writes=(
            ResultWrite("df", "enriched_df"),
            ResultWrite("count", "record_count"),
        )
    )
    assert result(("df", "enriched_df"), ("count", "record_count")) == Result(
        writes=(
            ResultWrite("df", "enriched_df"),
            ResultWrite("count", "record_count"),
        )
    )


def test_result_rejects_unrecognized_argument_forms():
    """result() raises ValueError for unrecognized overload shapes."""

    with pytest.raises(ValueError):
        result()
    with pytest.raises(ValueError):
        result(123)
    with pytest.raises(ValueError):
        result(("df", "enriched_df"), "count")


def test_return_without_args_exits_without_declaring_outputs():
    """return_() yields Return(outputs=None)."""

    assert return_() == Return(outputs=None)


def test_return_with_binding_names_and_custom_mapping_preserves_args():
    """return_(*args) stores output declarations exactly as passed."""

    assert return_("df", "count") == Return(outputs=("df", "count"))
    assert return_({"out": "enriched_df"}) == Return(outputs=({"out": "enriched_df"},))
