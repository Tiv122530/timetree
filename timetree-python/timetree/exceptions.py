class TimeTreeError(Exception):
    """Base exception for TimeTree API errors."""

    def __init__(self, message: str, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class AuthError(TimeTreeError):
    """Raised when authentication fails (401 / 400 on signin)."""


class NotFoundError(TimeTreeError):
    """Raised when a resource is not found (404)."""


class RateLimitError(TimeTreeError):
    """Raised when the API rate limit is exceeded (429)."""
