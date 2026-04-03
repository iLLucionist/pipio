from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

from pipio.nodes import Node


class FrozenState:
    """A read-only snapshot of run state."""

    def __init__(self, data: dict):
        object.__setattr__(self, "_data", dict(data))

    def __getattr__(self, key: str) -> Any:
        """Read one stored state value by attribute."""

        try:
            return self._data[key]
        except KeyError as exc:
            raise AttributeError(key) from exc

    def __setattr__(self, key: str, value: Any) -> None:
        """Reject all writes after the snapshot is taken."""

        raise AttributeError("FrozenState is immutable")

    def __getitem__(self, key: str) -> Any:
        """Read one stored state value by key."""

        return self._data[key]


class State:
    """A mutable accumulator for one pipeline run."""

    def __init__(self):
        object.__setattr__(self, "_data", {})

    def __getattr__(self, key: str) -> Any:
        """Read one state value by attribute."""

        if key.startswith("_"):
            raise AttributeError(key)
        return self._data.get(key)

    def __setattr__(self, key: str, value: Any) -> None:
        """Write one state value by attribute."""

        if key.startswith("_"):
            object.__setattr__(self, key, value)
        else:
            self._data[key] = value

    def get(self, key: str, default=None) -> Any:
        """Read one state value by key with a default."""

        return self._data.get(key, default)

    def set(self, key: str, value: Any) -> None:
        """Write one state value by key."""

        self._data[key] = value

    def update(self, key: str, fn) -> None:
        """Replace one state value using read-modify-write."""

        self._data[key] = fn(self._data.get(key))

    def append(self, key: str, value: Any) -> None:
        """Append one value into a list slot."""

        if key not in self._data:
            self._data[key] = []
        self._data[key].append(value)

    def increment(self, key: str, n: int = 1) -> None:
        """Increase one integer slot by n."""

        self._data[key] = self._data.get(key, 0) + n

    def snapshot(self) -> FrozenState:
        """Freeze the current state into a copied snapshot."""

        return FrozenState(self._data)


@dataclass(frozen=True)
class RunSummary:
    """A stub summary shape for one pipeline run."""

    status: str = ""
    succeeded: bool = False
    duration: float = 0.0
    steps: tuple = ()
    errors: tuple = ()
    manifest: dict = field(default_factory=dict)
    state: Any = None


@dataclass(frozen=True, init=False)
class Context:
    """A frozen environment for one pipeline run."""

    entity: str = ""
    entity_set: str = ""
    run_id: str = field(default_factory=lambda: str(uuid4()))
    utc: datetime = field(default_factory=lambda: datetime.now(UTC))
    base_path: str = ""
    config_path: str = ""
    initial_load: bool = False
    toggles: dict = field(default_factory=dict)
    stages: dict = field(default_factory=dict)
    strategies: dict = field(default_factory=dict)
    state: State = field(default_factory=State)

    def __init__(self, **kwargs: Any):
        """Store the framework fields and any extra flat fields as given."""

        defaults = {
            "entity": "",
            "entity_set": "",
            "run_id": str(uuid4()),
            "utc": datetime.now(UTC),
            "base_path": "",
            "config_path": "",
            "initial_load": False,
            "toggles": {},
            "stages": {},
            "strategies": {},
            "state": State(),
        }
        defaults.update(kwargs)
        for key, value in defaults.items():
            object.__setattr__(self, key, value)


def run(pipeline: list[Node], ctx: Context):
    """Reserve the execution entrypoint."""

    raise NotImplementedError("run() is not yet implemented")


def validate(pipeline: list[Node], ctx: Context):
    """Reserve the validation entrypoint."""

    raise NotImplementedError("validate() is not yet implemented")


def describe(pipeline: list[Node]):
    """Reserve the plan-description entrypoint."""

    raise NotImplementedError("describe() is not yet implemented")


__all__ = [
    "FrozenState",
    "State",
    "RunSummary",
    "Context",
    "run",
    "validate",
    "describe",
]
