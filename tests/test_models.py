"""Tests for data models."""

import pytest
from datetime import datetime
from fingerprint_login.models import User


def test_user_creation():
    """Test creating a User object."""
    user = User(
        id=1,
        username="testuser",
        password_hash="hashed_password",
        salt="random_salt",
        fingerprint_template=b"template_data",
        is_active=True,
    )
    assert user.id == 1
    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"
    assert user.salt == "random_salt"
    assert user.fingerprint_template == b"template_data"
    assert user.is_active is True


def test_user_default_values():
    """Test User with default values."""
    user = User(username="testuser", password_hash="hashed", salt="salt")
    assert user.id is None
    assert user.fingerprint_template is None
    assert user.is_active is True
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)


def test_user_to_dict():
    """Test converting User to dictionary."""
    user = User(
        id=1, username="testuser", password_hash="hashed", salt="salt", is_active=True
    )
    user_dict = user.to_dict()
    assert user_dict["id"] == 1
    assert user_dict["username"] == "testuser"
    assert user_dict["is_active"] is True
    assert "password_hash" not in user_dict  # Should not expose password


def test_user_from_dict():
    """Test creating User from dictionary."""
    data = {
        "id": 1,
        "username": "testuser",
        "password_hash": "hashed",
        "salt": "salt",
        "fingerprint_template": None,
        "is_active": True,
    }
    user = User.from_dict(data)
    assert user.id == 1
    assert user.username == "testuser"
    assert user.is_active is True


def test_user_repr():
    """Test User string representation."""
    user = User(id=1, username="testuser", password_hash="h", salt="s")
    assert "testuser" in repr(user)
    assert "1" in repr(user)


def test_user_to_dict_insecure():
    """Test to_dict with secure=False includes sensitive data."""
    user = User(
        id=1,
        username="testuser",
        password_hash="hashed",
        salt="salt",
        fingerprint_template=b"template",
        is_active=True,
    )
    user_dict = user.to_dict(secure=False)
    assert user_dict["password_hash"] == "hashed"
    assert user_dict["salt"] == "salt"
    assert user_dict["fingerprint_template"] == b"template"


def test_user_from_dict_with_datetime_strings():
    """Test from_dict parses datetime strings correctly."""
    from datetime import datetime

    created = datetime.now()
    updated = datetime.now()

    data = {
        "id": 1,
        "username": "testuser",
        "password_hash": "hashed",
        "salt": "salt",
        "fingerprint_template": None,
        "is_active": True,
        "created_at": created.isoformat(),
        "updated_at": updated.isoformat(),
    }
    user = User.from_dict(data)
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)
