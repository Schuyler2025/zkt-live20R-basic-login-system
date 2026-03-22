"""Integration tests for the fingerprint login system."""

import pytest
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.main import LoginCLI
from fingerprint_login.exceptions import (
    InvalidCredentialsError,
    AccountLockedError,
    InactiveUserError,
)


@pytest.fixture
def integration_db():
    """Create integration test database."""
    test_db_path = "test_integration.db"
    db = Database(test_db_path)
    db.init_database()
    yield db
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


def test_full_registration_flow(integration_db):
    """Test complete user registration."""
    auth = AuthManager(integration_db)

    # Register user
    user = auth.register_user("testuser", "password123")
    assert user.username == "testuser"
    assert user.fingerprint_template is None

    # Verify user exists
    found_user = integration_db.get_user_by_username("testuser")
    assert found_user is not None
    assert found_user.id == user.id


def test_full_login_flow_password_only(integration_db):
    """Test login without fingerprint."""
    auth = AuthManager(integration_db)

    # Register user
    auth.register_user("testuser", "password123")

    # Login
    user = auth.authenticate("testuser", "password123")
    assert user.username == "testuser"


def test_login_with_wrong_password(integration_db):
    """Test login fails with wrong password."""
    auth = AuthManager(integration_db)
    auth.register_user("testuser", "password123")

    with pytest.raises(InvalidCredentialsError):
        auth.authenticate("testuser", "wrongpassword")


def test_account_lockout_flow(integration_db):
    """Test complete lockout flow."""
    auth = AuthManager(integration_db)
    user = auth.register_user("testuser", "password123")

    # Fail 5 times
    for i in range(5):
        with pytest.raises(InvalidCredentialsError):
            auth.authenticate("testuser", "wrongpassword")

    # Next attempt should be locked
    with pytest.raises(AccountLockedError):
        auth.authenticate("testuser", "password123")

    # Verify lockout record exists
    assert integration_db.is_user_locked(user.id) is True


def test_admin_unlock_flow(integration_db):
    """Test admin unlocking a locked account."""
    auth = AuthManager(integration_db)
    user = auth.register_user("testuser", "password123")

    # Lock account
    integration_db.create_lockout(
        user.id, datetime.now() + timedelta(minutes=30), "Test lockout"
    )

    # Verify locked
    assert integration_db.is_user_locked(user.id) is True

    # Admin unlock
    assert auth.unlock_account(user.id) is True

    # Verify unlocked
    assert integration_db.is_user_locked(user.id) is False

    # Can login now
    logged_in = auth.authenticate("testuser", "password123")
    assert logged_in.username == "testuser"


def test_user_disable_enable_flow(integration_db):
    """Test disabling and enabling user."""
    auth = AuthManager(integration_db)
    user = auth.register_user("testuser", "password123")

    # Disable user
    assert integration_db.disable_user(user.id) is True

    # Try to login - should fail
    with pytest.raises(InactiveUserError):
        auth.authenticate("testuser", "password123")

    # Enable user
    assert integration_db.enable_user(user.id) is True

    # Can login now
    logged_in = auth.authenticate("testuser", "password123")
    assert logged_in.username == "testuser"


def test_multiple_users(integration_db):
    """Test system with multiple users."""
    auth = AuthManager(integration_db)

    # Register multiple users
    users = []
    for i in range(3):
        user = auth.register_user(f"user{i}", f"password{i}")
        users.append(user)

    # Verify all exist
    all_users = integration_db.get_all_users()
    assert len(all_users) == 3

    # Each can login
    for i, user in enumerate(users):
        logged_in = auth.authenticate(f"user{i}", f"password{i}")
        assert logged_in.id == user.id


def test_audit_logging(integration_db):
    """Test that login attempts are logged."""
    auth = AuthManager(integration_db)
    user = auth.register_user("testuser", "password123")

    # Successful login
    auth.authenticate("testuser", "password123")

    # Failed login
    try:
        auth.authenticate("testuser", "wrongpassword")
    except:
        pass

    # Check logs
    attempts = integration_db.get_recent_login_attempts(user.id, limit=10)
    assert len(attempts) >= 2

    # Should have one success and one failure
    success_count = sum(1 for a in attempts if a["success"])
    failure_count = sum(1 for a in attempts if not a["success"])

    assert success_count >= 1
    assert failure_count >= 1


def test_cli_initialization(integration_db):
    """Test CLI initialization."""
    cli = LoginCLI()
    cli.db = integration_db
    cli.auth = AuthManager(integration_db)

    # Should not raise any exceptions
    cli.db.init_database()
    users = cli.db.get_all_users()
    assert isinstance(users, list)


def test_concurrent_failed_attempts(integration_db):
    """Test that failed attempts accumulate correctly."""
    auth = AuthManager(integration_db)
    user = auth.register_user("testuser", "password123")

    # Fail 3 times
    for i in range(3):
        with pytest.raises(InvalidCredentialsError):
            auth.authenticate("testuser", "wrongpassword")

    # Check that we have 3 failed attempts
    attempts = integration_db.get_recent_login_attempts(user.id, limit=10)
    failed_count = sum(1 for a in attempts if not a["success"])
    assert failed_count == 3

    # Account should not be locked yet
    assert integration_db.is_user_locked(user.id) is False

    # Fail 2 more times
    for i in range(2):
        with pytest.raises(InvalidCredentialsError):
            auth.authenticate("testuser", "wrongpassword")

    # Now account should be locked
    assert integration_db.is_user_locked(user.id) is True
