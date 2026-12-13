"""CafeMS – Core Domain Exceptions.

Use these exceptions in service-layer functions so business logic stays
decoupled from Django HTTP / DRF transport details.
"""


class CafeMSError(Exception):
    """Base exception for all CafeMS domain/service errors."""

    default_message = "An unexpected application error occurred."
    default_code = "application_error"
    status_code = 400

    def __init__(self, message=None, code=None, status_code=None, details=None):
        self.message = message or self.default_message
        self.code = code or self.default_code
        if status_code is not None:
            self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class ValidationError(CafeMSError):
    """Raised when input data fails domain validation."""

    default_message = "Invalid input data."
    default_code = "validation_error"
    status_code = 400


class PermissionDeniedError(CafeMSError):
    """Raised when the user lacks permission for a domain action."""

    default_message = "You do not have permission to perform this action."
    default_code = "permission_denied"
    status_code = 403


class NotFoundError(CafeMSError):
    """Raised when a requested domain object does not exist."""

    default_message = "Requested resource was not found."
    default_code = "not_found"
    status_code = 404


class ConflictError(CafeMSError):
    """Raised on duplicate/conflicting state transitions."""

    default_message = "The request conflicts with the current resource state."
    default_code = "conflict"
    status_code = 409


class BusinessRuleError(CafeMSError):
    """Raised when a business rule (e.g. cutoff time, quota) is violated."""

    default_message = "Operation violates a business rule."
    default_code = "business_rule_violation"
    status_code = 422
