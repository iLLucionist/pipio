from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class _IndexedStr(str):
    """Internal marker for index-path string access."""


class _IndexedInt(int):
    """Internal marker for index-path integer access."""


def _wrap_index_key(key: str | int) -> str | int:
    if isinstance(key, int):
        return _IndexedInt(key)
    return _IndexedStr(key)


def _is_index_key(key: object) -> bool:
    return isinstance(key, (_IndexedStr, _IndexedInt))


@dataclass(frozen=True)
class Ref:
    """A read path into a binding."""

    name: str
    path: tuple[str | int, ...] = ()

    def __getattr__(self, key: str) -> Ref:
        if key.startswith("_"):
            raise AttributeError(key)
        return Ref(self.name, self.path + (key,))

    def __getitem__(self, key: str | int) -> Ref:
        return Ref(self.name, self.path + (_wrap_index_key(key),))

    def __eq__(self, other) -> Predicate:  # type: ignore[override]
        return Predicate(self, "==", other)

    def __ne__(self, other) -> Predicate:  # type: ignore[override]
        return Predicate(self, "!=", other)

    def __lt__(self, other) -> Predicate:
        return Predicate(self, "<", other)

    def __le__(self, other) -> Predicate:
        return Predicate(self, "<=", other)

    def __gt__(self, other) -> Predicate:
        return Predicate(self, ">", other)

    def __ge__(self, other) -> Predicate:
        return Predicate(self, ">=", other)

    def __and__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "|", other)

    def __hash__(self) -> int:
        return hash((self.name, self.path))

    def set(self, fn):
        """Turn this path into a write."""

        from pipio.nodes.core import Mutate

        if self.path and _is_index_key(self.path[-1]):
            return RefSet(target=Ref(self.name, self.path), fn=fn)
        return Mutate(target=self, fn=fn)


@dataclass(frozen=True)
class RefSet:
    """A deferred write against a ref path."""

    target: Ref
    fn: Any


@dataclass(frozen=True)
class Predicate:
    """A comparison that has not run yet."""

    ref: Any
    op: str
    value: Any

    def __and__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "|", other)

    def __hash__(self) -> int:
        return hash((self.ref, self.op))


@dataclass(frozen=True)
class BinaryPredicate:
    """Two predicates joined into one."""

    left: Any
    op: str
    right: Any

    def __and__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "|", other)


@dataclass(frozen=True)
class StateRead:
    """A read path into run state."""

    key: str
    path: tuple[str | int, ...] = ()

    def __getattr__(self, key: str) -> StateRead:
        if key.startswith("_") or key == "set":
            raise AttributeError(key)
        return StateRead(self.key, self.path + (key,))

    def __getitem__(self, key: str | int) -> StateRead:
        return StateRead(self.key, self.path + (key,))

    def __eq__(self, other) -> Predicate:  # type: ignore[override]
        return Predicate(self, "==", other)

    def __ne__(self, other) -> Predicate:  # type: ignore[override]
        return Predicate(self, "!=", other)

    def __lt__(self, other) -> Predicate:
        return Predicate(self, "<", other)

    def __le__(self, other) -> Predicate:
        return Predicate(self, "<=", other)

    def __gt__(self, other) -> Predicate:
        return Predicate(self, ">", other)

    def __ge__(self, other) -> Predicate:
        return Predicate(self, ">=", other)

    def __and__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "&", other)

    def __or__(self, other) -> BinaryPredicate:
        return BinaryPredicate(self, "|", other)

    def __hash__(self) -> int:
        return hash((self.key, self.path))
