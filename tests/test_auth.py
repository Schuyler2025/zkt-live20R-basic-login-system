"""Tests for authentication logic."""

import pytest
import bcrypt
import os
import sqlite3
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from fingerprint_login.auth import AuthManager
from fingerprint_login.database import Database
from fingerprint_login.exceptions import (
    InvalidCredentialsError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError,
)


@pytest.fixture
def auth_manager():
    """Create auth manager with temporary database."""
    test_db_path = "test_auth.db"
    db = Database(test_db_path)
    db.init_database()

    auth = AuthManager(db)
    yield auth

    # Cleanup
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


def test_hash_password():
    """Test password hashing."""
    password = "testpassword123"
    hashed = AuthManager.hash_password(password)

    assert hashed != password
    assert bcrypt.checkpw(password.encode(), hashed)


def test_verify_password():
    """Test password verification."""
    password = "testpassword123"
    hashed = AuthManager.hash_password(password)

    assert AuthManager.verify_password(password, hashed) is True
    assert AuthManager.verify_password("wrongpassword", hashed) is False


def test_register_user(auth_manager):
    """Test user registration."""
    user = auth_manager.register_user("newuser", "password123")

    assert user.username == "newuser"
    assert user.id is not None
    assert user.password_hash is not None
    assert AuthManager.verify_password("password123", user.password_hash)


def test_register_duplicate_username(auth_manager):
    """Test registering duplicate username raises error."""
    auth_manager.register_user("testuser", "password123")

    with pytest.raises(sqlite3.IntegrityError):
        auth_manager.register_user("testuser", "password456")


def test_authenticate_success(auth_manager):
    """Test successful authentication."""
    auth_manager.register_user("testuser", "password123")

    user = auth_manager.authenticate("testuser", "password123")

    assert user.username == "testuser"


def test_authenticate_wrong_password(auth_manager):
    """Test authentication with wrong password."""
    auth_manager.register_user("testuser", "password123")

    with pytest.raises(InvalidCredentialsError):
        auth_manager.authenticate("testuser", "wrongpassword")


def test_authenticate_nonexistent_user(auth_manager):
    """Test authentication with non-existent user."""
    with pytest.raises(UserNotFoundError):
        auth_manager.authenticate("nonexistent", "password123")


def test_authenticate_inactive_user(auth_manager):
    """Test authentication with disabled user."""
    user = auth_manager.register_user("testuser", "password123")
    auth_manager.db.disable_user(user.id)

    with pytest.raises(InactiveUserError):
        auth_manager.authenticate("testuser", "password123")


def test_account_lockout_after_max_attempts(auth_manager):
    """Test account locks after max failed attempts."""
    user = auth_manager.register_user("testuser", "password123")

    # Fail 5 times
    for _ in range(5):
        with pytest.raises(InvalidCredentialsError):
            auth_manager.authenticate("testuser", "wrongpassword")

    # Next attempt should be locked
    with pytest.raises(AccountLockedError):
        auth_manager.authenticate("testuser", "password123")


def test_lockout_prevents_authentication(auth_manager):
    """Test that locked account cannot authenticate."""
    user = auth_manager.register_user("testuser", "password123")

    # Lock the account
    auth_manager.db.create_lockout(
        user.id, datetime.now() + timedelta(minutes=30), "Test lockout"
    )

    with pytest.raises(AccountLockedError):
        auth_manager.authenticate("testuser", "password123")


def test_successful_login_resets_failed_attempts(auth_manager):
    """Test successful login clears failed attempt count."""
    user = auth_manager.register_user("testuser", "password123")

    # Fail 3 times
    for _ in range(3):
        try:
            auth_manager.authenticate("testuser", "wrongpassword")
        except InvalidCredentialsError:
            pass

    # Verify count
    assert auth_manager.db.get_failed_attempts_count(user.id) == 3

    # Success
    auth_manager.authenticate("testuser", "password123")

    # Should not be locked even after 3 more failures
    for _ in range(3):
        try:
            auth_manager.authenticate("testuser", "wrongpassword")
        except InvalidCredentialsError:
            pass

    # Should still work (not locked)
    auth_manager.authenticate("testuser", "password123")


def test_validate_password_strength():
    """Test password strength validation."""
    # Too short
    assert AuthManager.validate_password_strength("short") is False

    # Valid
    assert AuthManager.validate_password_strength("validpassword123") is True

    # Exactly minimum length
    assert AuthManager.validate_password_strength("12345678") is True
