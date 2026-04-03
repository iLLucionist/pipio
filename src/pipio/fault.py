class Halt:
    """Any branch failure halts all parallel branches."""


class Continue:
    """All branches run; errors collected and re-raised at join."""


__all__ = ["Halt", "Continue"]
