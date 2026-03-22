"""Custom exception classes for the fingerprint login system."""


class AuthenticationError(Exception):
    """Base class for authentication-related errors."""

    pass


class InvalidCredentialsError(AuthenticationError):
    """Raised when username or password is invalid."""

    pass


class FingerprintMismatchError(AuthenticationError):
    """Raised when fingerprint verification fails."""

    pass


class AccountLockedError(AuthenticationError):
    """Raised when account is locked due to too many failed attempts."""

    def __init__(self, unlock_time=None, message=None):
        self.unlock_time = unlock_time
        if message is None and unlock_time:
            from datetime import datetime
            import math

            remaining = unlock_time - datetime.now()
            minutes = math.ceil(remaining.total_seconds() / 60)
            message = f"Account is locked. Try again after {minutes} minutes"
        super().__init__(message)


class UserNotFoundError(AuthenticationError):
    """Raised when user is not found in database."""

    pass


class InactiveUserError(AuthenticationError):
    """Raised when user account is disabled."""

    pass


class DeviceError(Exception):
    """Base class for fingerprint device errors."""

    pass


class DeviceNotFoundError(DeviceError):
    """Raised when fingerprint scanner is not connected."""

    pass


class DeviceInitError(DeviceError):
    """Raised when SDK initialization fails."""

    pass


class DeviceBusyError(DeviceError):
    """Raised when device is in use by another process."""

    pass


class CaptureTimeoutError(DeviceError):
    """Raised when no finger is detected within timeout."""

    pass


class TemplateCorruptedError(DeviceError):
    """Raised when stored fingerprint template is invalid."""

    pass
