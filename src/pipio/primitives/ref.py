from pipio.nodes.ref import Ref, StateRead


def ref(name: str) -> Ref:
    """Start a path from a binding name."""

    return Ref(name=name, path=())


def state(key: str) -> StateRead:
    """Start a path from state."""

    return StateRead(key=key, path=())


__all__ = ["ref", "state"]
