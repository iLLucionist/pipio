class PipelineError(Exception):
    """The pipeline failed, but the story is still here."""

    def __init__(self, message: str = "", summary=None, cause=None):
        super().__init__(message)
        self.summary = summary
        self.cause = cause


class RetryableError(Exception):
    """This one can take another shot."""

    pass


class RateLimitError(RetryableError):
    """The gate is closed for now."""

    pass


class NotFoundError(Exception):
    """The thing you asked for is not there."""

    pass


class NonRecoverableError(Exception):
    """Stop here. The run cannot make this right."""

    pass


class ParallelStateConflict(Exception):
    """Raised when two parallel branches write to the same scalar state key."""


__all__ = [
    "PipelineError",
    "RetryableError",
    "RateLimitError",
    "NotFoundError",
    "NonRecoverableError",
    "ParallelStateConflict",
]
