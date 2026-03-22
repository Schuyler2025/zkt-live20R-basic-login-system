"""Authentication logic for the fingerprint login system."""

import bcrypt
from datetime import datetime, timedelta
from typing import Optional
from fingerprint_login.database import Database
from fingerprint_login.models import User
from fingerprint_login.config import (
    MAX_LOGIN_ATTEMPTS,
    LOCKOUT_DURATION_MINUTES,
    MIN_PASSWORD_LENGTH,
)
from fingerprint_login.exceptions import (
    InvalidCredentialsError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError,
)


class AuthManager:
    """Manages authentication operations."""

    def __init__(self, database: Database):
        """Initialize auth manager.

        Args:
            database: Database instance
        """
        self.db = database

    @staticmethod
    def hash_password(password: str) -> bytes:
        """Hash a password using bcrypt.

        Args:
            password: Plain text password

        Returns:
            Bcrypt hashed password
        """
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    @staticmethod
    def verify_password(password: str, hashed: bytes) -> bool:
        """Verify a password against its hash.

        Args:
            password: Plain text password
            hashed: Bcrypt hashed password

        Returns:
            True if password matches
        """
        return bcrypt.checkpw(password.encode("utf-8"), hashed)

    @staticmethod
    def validate_password_strength(password: str) -> bool:
        """Check if password meets minimum requirements.

        Args:
            password: Password to validate

        Returns:
            True if password is strong enough
        """
        return len(password) >= MIN_PASSWORD_LENGTH

    def register_user(self, username: str, password: str) -> User:
        """Register a new user.

        Args:
            username: Unique username
            password: Plain text password

        Returns:
            Created User object

        Raises:
            ValueError: If password is too weak
            sqlite3.IntegrityError: If username exists
        """
        if not self.validate_password_strength(password):
            raise ValueError(
                f"Password must be at least {MIN_PASSWORD_LENGTH} characters"
            )

        password_hash = self.hash_password(password)
        salt = password_hash[:29].decode("utf-8")  # bcrypt salt is first 29 chars

        return self.db.create_user(username, password_hash, salt)

    def check_lockout(self, user_id: int) -> Optional[datetime]:
        """Check if user account is locked.

        Args:
            user_id: User ID to check

        Returns:
            Unlock datetime if locked, None otherwise
        """
        if self.db.is_user_locked(user_id):
            lockout_info = self.db.get_lockout_info(user_id)
            if lockout_info:
                return datetime.fromisoformat(lockout_info["unlock_time"])
        return None

    def lock_account(
        self, user_id: int, reason: str = "Too many failed attempts"
    ) -> None:
        """Lock a user account.

        Args:
            user_id: User ID to lock
            reason: Reason for lockout
        """
        unlock_time = datetime.now() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
        self.db.create_lockout(user_id, unlock_time, reason)

    def unlock_account(self, user_id: int) -> bool:
        """Manually unlock a user account.

        Args:
            user_id: User ID to unlock

        Returns:
            True if successful
        """
        # Clear any active lockouts for this user
        conn = self.db._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM lockouts WHERE user_id = ? AND unlock_time > CURRENT_TIMESTAMP",
            (user_id,),
        )

        conn.commit()
        success = cursor.rowcount > 0
        conn.close()

        return success

    def authenticate(
        self, username: str, password: str, ip_address: str = "127.0.0.1"
    ) -> User:
        """Authenticate a user with username and password.

        This is the first factor of two-factor authentication.

        Args:
            username: Username
            password: Plain text password
            ip_address: Client IP for logging

        Returns:
            User object if authentication succeeds

        Raises:
            UserNotFoundError: If user doesn't exist
            InactiveUserError: If user account is disabled
            AccountLockedError: If account is locked
            InvalidCredentialsError: If password is wrong
        """
        # Get user
        user = self.db.get_user_by_username(username)

        if user is None:
            # Log attempt with no user_id for audit
            self.db.log_login_attempt(None, False, ip_address, "user_not_found")
            raise UserNotFoundError("Invalid credentials")

        # Check if account is active
        if not user.is_active:
            self.db.log_login_attempt(user.id, False, ip_address, "inactive_user")
            raise InactiveUserError("Account is disabled")

        # Check if account is locked
        unlock_time = self.check_lockout(user.id)
        if unlock_time:
            self.db.log_login_attempt(user.id, False, ip_address, "account_locked")
            raise AccountLockedError(unlock_time)

        # Verify password
        if not self.verify_password(password, user.password_hash):
            # Log failed attempt
            self.db.log_login_attempt(user.id, False, ip_address, "invalid_password")

            # Check if we should lock account (lock on >= MAX, error raised on next attempt via check_lockout)
            failed_count = self.db.get_failed_attempts_count(
                user.id, minutes=LOCKOUT_DURATION_MINUTES
            )
            if failed_count >= MAX_LOGIN_ATTEMPTS:
                self.lock_account(user.id)

            raise InvalidCredentialsError("Invalid credentials")

        # Success! Log it and clear failed attempts
        self.db.log_login_attempt(user.id, True, ip_address, None)
        self._clear_failed_attempts(user.id)

        return user

    def _clear_failed_attempts(self, user_id: int) -> None:
        """Clear failed login attempts for a user.

        Args:
            user_id: User ID to clear attempts for
        """
        conn = self.db._get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM login_attempts WHERE user_id = ? AND success = 0", (user_id,)
        )

        conn.commit()
        conn.close()

    def verify_fingerprint(self, user: User, template: bytes) -> bool:
        """Verify a fingerprint against user's stored template.

        This is the second factor of two-factor authentication.

        Args:
            user: User to verify
            template: Captured fingerprint template

        Returns:
            True if fingerprint matches

        Raises:
            FingerprintMismatchError: If fingerprint doesn't match
        """
        from fingerprint_login.exceptions import FingerprintMismatchError

        if user.fingerprint_template is None:
            raise FingerprintMismatchError("No fingerprint enrolled for this user")

        # This will be implemented in fingerprint.py
        # For now, we compare the templates directly
        # In real implementation, this would use SDK matching
        if template == user.fingerprint_template:
            return True

        raise FingerprintMismatchError("Fingerprint does not match")
