"""
Domain-level exceptions. Routers translate these to HTTP responses.
"""


class DomainError(Exception):
    """Base class for all business-rule errors."""
    status_code = 400


class NotFoundError(DomainError):
    status_code = 404


class ConflictError(DomainError):
    status_code = 409


class ValidationError(DomainError):
    status_code = 422


class InvalidStatusTransitionError(DomainError):
    status_code = 400


class AuthenticationError(DomainError):
    status_code = 401
