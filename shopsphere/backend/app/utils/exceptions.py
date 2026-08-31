"""
Domain-level exceptions. Services raise these; app/middleware/error_handler.py
is the single place that turns them into the standard response envelope.
"""


class AppError(Exception):
    status_code = 500
    message = "An unexpected error occurred."

    def __init__(self, message=None, status_code=None, errors=None):
        super().__init__(message or self.message)
        if message:
            self.message = message
        if status_code:
            self.status_code = status_code
        self.errors = errors


class NotFoundError(AppError):
    status_code = 404
    message = "Resource not found."


class ValidationError(AppError):
    status_code = 400
    message = "Invalid request data."


class ConflictError(AppError):
    status_code = 409
    message = "Request conflicts with current state."


class InsufficientStockError(ConflictError):
    message = "Insufficient stock for one or more products."


class AuthenticationError(AppError):
    status_code = 401
    message = "Authentication failed."


class AuthorizationError(AppError):
    status_code = 403
    message = "You do not have permission to perform this action."


class PaymentError(AppError):
    status_code = 402
    message = "Payment could not be processed."
