"""Tests for database operations."""

import pytest
import os
import sqlite3
from datetime import datetime, timedelta
from fingerprint_login.database import Database
from fingerprint_login.models import User
from fingerprint_login.config import DATABASE_PATH


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    test_db_path = "test_auth_system.db"
    db = Database(test_db_path)
    db.init_database()
    yield db
    # Cleanup
    if os.path.exists(test_db_path):
        os.remove(test_db_path)


def test_database_initialization(temp_db):
    """Test database creates tables."""
    conn = sqlite3.connect(temp_db.db_path)
    cursor = conn.cursor()

    # Check users table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
    assert cursor.fetchone() is not None

    # Check login_attempts table exists
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='login_attempts'"
    )
    assert cursor.fetchone() is not None

    # Check lockouts table exists
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='lockouts'"
    )
    assert cursor.fetchone() is not None

    conn.close()


def test_create_user(temp_db):
    """Test creating a new user."""
    user = temp_db.create_user(username="testuser", password_hash="hashed_password")

    assert user.id is not None
    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"


def test_get_user_by_username(temp_db):
    """Test retrieving user by username."""
    # Create user first
    temp_db.create_user("testuser", "hash")

    # Retrieve user
    user = temp_db.get_user_by_username("testuser")

    assert user is not None
    assert user.username == "testuser"
    assert user.password_hash == "hash"


def test_get_nonexistent_user(temp_db):
    """Test retrieving non-existent user returns None."""
    user = temp_db.get_user_by_username("nonexistent")
    assert user is None


def test_duplicate_username_raises_error(temp_db):
    """Test creating duplicate username raises error."""
    temp_db.create_user("testuser", "hash1")

    with pytest.raises(sqlite3.IntegrityError):
        temp_db.create_user("testuser", "hash2")


def test_update_user_fingerprint(temp_db):
    """Test updating user's fingerprint template."""
    user = temp_db.create_user("testuser", "hash")

    template = b"fingerprint_template_data"
    success = temp_db.update_user_fingerprint(user.id, template)

    assert success is True

    # Verify update
    updated_user = temp_db.get_user_by_username("testuser")
    assert updated_user.fingerprint_template == template


def test_log_login_attempt(temp_db):
    """Test logging login attempts."""
    user = temp_db.create_user("testuser", "hash")

    temp_db.log_login_attempt(
        user_id=user.id, success=True, ip_address="127.0.0.1", failure_reason=None
    )

    # Verify attempt was logged
    attempts = temp_db.get_recent_login_attempts(user.id, limit=1)
    assert len(attempts) == 1
    assert attempts[0]["success"] == 1
    assert attempts[0]["ip_address"] == "127.0.0.1"


def test_get_failed_attempts_count(temp_db):
    """Test counting recent failed attempts."""
    user = temp_db.create_user("testuser", "hash")

    # Log 3 failed attempts
    for _ in range(3):
        temp_db.log_login_attempt(user.id, False, "127.0.0.1", "password")

    count = temp_db.get_failed_attempts_count(user.id, minutes=60)
    assert count == 3


def test_lockout_operations(temp_db):
    """Test lockout creation and checking."""
    user = temp_db.create_user("testuser", "hash")

    # Initially not locked
    assert temp_db.is_user_locked(user.id) is False

    # Create lockout
    unlock_time = datetime.now() + timedelta(minutes=30)
    temp_db.create_lockout(user.id, unlock_time, "Too many failed attempts")

    # Should be locked now
    assert temp_db.is_user_locked(user.id) is True

    # Get lockout info
    lockout_info = temp_db.get_lockout_info(user.id)
    assert lockout_info is not None
    assert lockout_info["reason"] == "Too many failed attempts"


def test_clear_expired_lockouts(temp_db):
    """Test clearing expired lockouts."""
    user = temp_db.create_user("testuser", "hash")

    # Create expired lockout
    past_time = datetime.now() - timedelta(minutes=1)
    temp_db.create_lockout(user.id, past_time, "Test")

    # Clear expired
    temp_db.clear_expired_lockouts()

    # Should not be locked anymore
    assert temp_db.is_user_locked(user.id) is False


def test_get_all_users(temp_db):
    """Test retrieving all users."""
    temp_db.create_user("user1", "hash1")
    temp_db.create_user("user2", "hash2")

    users = temp_db.get_all_users()
    assert len(users) == 2


def test_disable_enable_user(temp_db):
    """Test disabling and enabling user."""
    user = temp_db.create_user("testuser", "hash")

    # Disable
    assert temp_db.disable_user(user.id) is True
    disabled_user = temp_db.get_user_by_username("testuser")
    assert disabled_user.is_active is False

    # Enable
    assert temp_db.enable_user(user.id) is True
    enabled_user = temp_db.get_user_by_username("testuser")
    assert enabled_user.is_active is True


def test_update_user_fingerprint_invalid_user(temp_db):
    """Test updating fingerprint for non-existent user returns False."""
    result = temp_db.update_user_fingerprint(99999, b"template")
    assert result is False


def test_get_failed_attempts_count_zero(temp_db):
    """Test failed attempts count returns 0 for new user."""
    user = temp_db.create_user("testuser", "hash")
    count = temp_db.get_failed_attempts_count(user.id, minutes=60)
    assert count == 0
