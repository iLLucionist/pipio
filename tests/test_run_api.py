from dataclasses import FrozenInstanceError
from datetime import UTC, datetime

import pytest

from pipio import let
from pipio.run import Context, RunSummary, State, describe, run, validate


def test_run_summary_is_a_frozen_stub_shape():
    """RunSummary exposes the documented stub fields immutably."""

    summary = RunSummary(status="complete", succeeded=True, duration=1.5)

    assert summary.status == "complete"
    assert summary.succeeded is True
    assert summary.duration == 1.5
    assert summary.steps == ()
    assert summary.errors == ()
    assert summary.manifest == {}
    assert summary.state is None

    with pytest.raises(FrozenInstanceError):
        summary.status = "failed"


def test_context_stores_framework_defaults_and_extra_flat_fields():
    """Context stores minimum fields and accepts extra flat fields."""

    ctx = Context(
        entity="msdyn_emission",
        base_path="/mnt/raw",
        initial_load=True,
        process_custom_dimensions=True,
        connection="mock",
    )

    assert ctx.entity == "msdyn_emission"
    assert ctx.entity_set == ""
    assert ctx.base_path == "/mnt/raw"
    assert ctx.config_path == ""
    assert ctx.initial_load is True
    assert ctx.process_custom_dimensions is True
    assert ctx.connection == "mock"
    assert isinstance(ctx.run_id, str)
    assert isinstance(ctx.utc, datetime)
    assert ctx.utc.tzinfo == UTC
    assert ctx.toggles == {}
    assert ctx.stages == {}
    assert ctx.strategies == {}
    assert isinstance(ctx.state, State)


def test_context_preserves_callables_and_is_frozen_after_construction():
    """Context keeps lazy callables as-is and rejects mutation later."""

    lazy = lambda: "token"
    ctx = Context(change_token=lazy)

    assert ctx.change_token is lazy

    with pytest.raises(FrozenInstanceError):
        ctx.entity = "other"


def test_context_defaults_do_not_share_mutable_instances():
    """Context default dicts and state are isolated per instance."""

    left = Context()
    right = Context()
    left.toggles["x"] = True
    left.state.count = 3

    assert right.toggles == {}
    assert right.state.count is None


def test_run_validate_and_describe_raise_not_implemented():
    """The run API is present but still stubbed."""

    pipeline = [let(df=lambda: None)]
    ctx = Context()

    with pytest.raises(NotImplementedError, match="run\\(\\) is not yet implemented"):
        run(pipeline, ctx)
    with pytest.raises(
        NotImplementedError, match="validate\\(\\) is not yet implemented"
    ):
        validate(pipeline, ctx)
    with pytest.raises(
        NotImplementedError, match="describe\\(\\) is not yet implemented"
    ):
        describe(pipeline)
