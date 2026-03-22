"""Data models for the fingerprint login system."""

from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class User:
    """User model representing a system user."""

    username: str
    password_hash: str
    salt: str
    id: Optional[int] = None
    fingerprint_template: Optional[bytes] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    is_active: bool = True

    def __post_init__(self):
        """Set default timestamps if not provided."""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()

    def to_dict(self, secure: bool = True) -> dict:
        """Convert user to dictionary.

        Args:
            secure: If True, exclude sensitive fields like password_hash

        Returns:
            Dictionary representation of user
        """
        result = {
            "id": self.id,
            "username": self.username,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "has_fingerprint": self.fingerprint_template is not None,
        }

        if not secure:
            result["password_hash"] = self.password_hash
            result["salt"] = self.salt
            result["fingerprint_template"] = self.fingerprint_template

        return result

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        """Create User from dictionary.

        Args:
            data: Dictionary containing user data

        Returns:
            User instance
        """
        # Parse datetime strings if present
        created_at = data.get("created_at")
        if isinstance(created_at, str):
            created_at = datetime.fromisoformat(created_at)

        updated_at = data.get("updated_at")
        if isinstance(updated_at, str):
            updated_at = datetime.fromisoformat(updated_at)

        return cls(
            id=data.get("id"),
            username=data["username"],
            password_hash=data["password_hash"],
            salt=data["salt"],
            fingerprint_template=data.get("fingerprint_template"),
            created_at=created_at,
            updated_at=updated_at,
            is_active=bool(data.get("is_active", True)),
        )

    def __repr__(self) -> str:
        return (
            f"<User(id={self.id}, username='{self.username}', active={self.is_active})>"
        )
