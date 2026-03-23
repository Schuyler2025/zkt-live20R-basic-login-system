"""Tests for custom exceptions."""

import pytest
from fingerprint_login.exceptions import (
    AuthenticationError,
    InvalidCredentialsError,
    FingerprintMismatchError,
    AccountLockedError,
    DeviceNotFoundError,
    DeviceInitError,
    CaptureTimeoutError,
    TemplateCorruptedError,
    UserNotFoundError,
    InactiveUserError,
    DeviceBusyError,
)


def test_authentication_error_is_base_class():
    """Test that AuthenticationError can be caught for all auth errors."""
    with pytest.raises(AuthenticationError):
        raise InvalidCredentialsError("test")


def test_invalid_credentials_error():
    """Test InvalidCredentialsError raises correctly."""
    with pytest.raises(InvalidCredentialsError) as exc_info:
        raise InvalidCredentialsError("Invalid password")
    assert str(exc_info.value) == "Invalid password"


def test_fingerprint_mismatch_error():
    """Test FingerprintMismatchError raises correctly."""
    with pytest.raises(FingerprintMismatchError) as exc_info:
        raise FingerprintMismatchError("Fingerprint does not match")
    assert str(exc_info.value) == "Fingerprint does not match"


def test_account_locked_error():
    """Test AccountLockedError includes unlock time."""
    from datetime import datetime, timedelta

    unlock_time = datetime.now() + timedelta(minutes=30)
    with pytest.raises(AccountLockedError) as exc_info:
        raise AccountLockedError(unlock_time)
    assert "30" in str(exc_info.value)


def test_device_not_found_error():
    """Test DeviceNotFoundError raises correctly."""
    with pytest.raises(DeviceNotFoundError) as exc_info:
        raise DeviceNotFoundError("No device found")
    assert str(exc_info.value) == "No device found"


def test_device_init_error():
    """Test DeviceInitError raises correctly."""
    with pytest.raises(DeviceInitError) as exc_info:
        raise DeviceInitError("SDK init failed")
    assert str(exc_info.value) == "SDK init failed"


def test_capture_timeout_error():
    """Test CaptureTimeoutError raises correctly."""
    with pytest.raises(CaptureTimeoutError) as exc_info:
        raise CaptureTimeoutError("No finger detected")
    assert str(exc_info.value) == "No finger detected"


def test_template_corrupted_error():
    """Test TemplateCorruptedError raises correctly."""
    with pytest.raises(TemplateCorruptedError) as exc_info:
        raise TemplateCorruptedError("Template invalid")
    assert str(exc_info.value) == "Template invalid"


def test_user_not_found_error():
    """Test UserNotFoundError raises correctly."""
    with pytest.raises(UserNotFoundError) as exc_info:
        raise UserNotFoundError("User not found")
    assert str(exc_info.value) == "User not found"


def test_inactive_user_error():
    """Test InactiveUserError raises correctly."""
    with pytest.raises(InactiveUserError) as exc_info:
        raise InactiveUserError("User is inactive")
    assert str(exc_info.value) == "User is inactive"


def test_device_busy_error():
    """Test DeviceBusyError raises correctly."""
    with pytest.raises(DeviceBusyError) as exc_info:
        raise DeviceBusyError("Device is busy")
    assert str(exc_info.value) == "Device is busy"
