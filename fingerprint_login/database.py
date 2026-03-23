"""Database operations for the fingerprint login system."""

import sqlite3
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any
from fingerprint_login.models import User
from fingerprint_login.config import DATABASE_PATH


def _to_utc_string(dt: datetime) -> str:
    """Convert Python datetime to UTC string for SQLite."""
    # Ensure datetime has timezone info, convert to UTC
    if dt.tzinfo is None:
        # Assume local time, convert to UTC
        dt = dt.astimezone()
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class Database:
    """SQLite database manager for authentication system."""

    def __init__(self, db_path: str = DATABASE_PATH):
        """Initialize database connection.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path

    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_database(self) -> None:
        """Initialize database tables."""
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    fingerprint_template BLOB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            """)

            # Login attempts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS login_attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER REFERENCES users(id),
                    attempt_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    success BOOLEAN,
                    ip_address TEXT,
                    failure_reason TEXT
                )
            """)

            # Lockouts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS lockouts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER REFERENCES users(id),
                    lockout_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    unlock_time TIMESTAMP,
                    reason TEXT
                )
            """)

            conn.commit()
        finally:
            conn.close()

    def create_user(self, username: str, password_hash: str) -> User:
        """Create a new user.

        Args:
            username: Unique username
            password_hash: Bcrypt hashed password

        Returns:
            Created User object

        Raises:
            sqlite3.IntegrityError: If username already exists
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
                (username, password_hash, ""),
            )

            user_id = cursor.lastrowid
            conn.commit()

            return User(
                id=user_id, username=username, password_hash=password_hash, salt=""
            )
        finally:
            conn.close()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username.

        Args:
            username: Username to search for

        Returns:
            User object or None if not found
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM users WHERE username = ?", (username,))

            row = cursor.fetchone()

            if row is None:
                return None

            return User.from_dict(dict(row))
        finally:
            conn.close()

    def update_user_fingerprint(self, user_id: int, template: bytes) -> bool:
        """Update user's fingerprint template.

        Args:
            user_id: User ID
            template: Fingerprint template bytes

        Returns:
            True if successful
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE users SET fingerprint_template = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (template, user_id),
            )

            conn.commit()
            success = cursor.rowcount > 0

            return success
        finally:
            conn.close()

    def log_login_attempt(
        self,
        user_id: int,
        success: bool,
        ip_address: str,
        failure_reason: Optional[str],
    ) -> None:
        """Log a login attempt.

        Args:
            user_id: User ID
            success: Whether attempt succeeded
            ip_address: Client IP address
            failure_reason: Reason for failure (if any)
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                """INSERT INTO login_attempts 
                   (user_id, success, ip_address, failure_reason) 
                   VALUES (?, ?, ?, ?)""",
                (user_id, success, ip_address, failure_reason),
            )

            conn.commit()
        finally:
            conn.close()

    def get_recent_login_attempts(
        self, user_id: int, limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent login attempts for a user.

        Args:
            user_id: User ID
            limit: Maximum number of records

        Returns:
            List of attempt records
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                """SELECT * FROM login_attempts 
                   WHERE user_id = ? 
                   ORDER BY attempt_time DESC 
                   LIMIT ?""",
                (user_id, limit),
            )

            rows = cursor.fetchall()

            return [dict(row) for row in rows]
        finally:
            conn.close()

    def get_failed_attempts_count(self, user_id: int, minutes: int = 60) -> int:
        """Count recent failed login attempts.

        Args:
            user_id: User ID
            minutes: Time window in minutes

        Returns:
            Number of failed attempts
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            # Use SQLite datetime arithmetic to match SQLite's CURRENT_TIMESTAMP
            cursor.execute(
                """SELECT COUNT(*) FROM login_attempts 
                   WHERE user_id = ? AND success = 0 
                   AND attempt_time > datetime('now', ?)""",
                (user_id, f"-{minutes} minutes"),
            )

            count = cursor.fetchone()[0]

            return count
        finally:
            conn.close()

    def is_user_locked(self, user_id: int) -> bool:
        """Check if user account is currently locked.

        Args:
            user_id: User ID

        Returns:
            True if account is locked
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                """SELECT COUNT(*) FROM lockouts 
                   WHERE user_id = ? AND unlock_time > CURRENT_TIMESTAMP""",
                (user_id,),
            )

            count = cursor.fetchone()[0]

            return count > 0
        finally:
            conn.close()

    def get_lockout_info(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get lockout information for a user.

        Args:
            user_id: User ID

        Returns:
            Lockout info dict or None
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                """SELECT * FROM lockouts 
                   WHERE user_id = ? AND unlock_time > CURRENT_TIMESTAMP 
                   ORDER BY lockout_time DESC LIMIT 1""",
                (user_id,),
            )

            row = cursor.fetchone()

            if row is None:
                return None

            return dict(row)
        finally:
            conn.close()

    def create_lockout(self, user_id: int, unlock_time: datetime, reason: str) -> None:
        """Create a lockout record.

        Args:
            user_id: User ID
            unlock_time: When the lockout expires
            reason: Reason for lockout
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            # Convert Python datetime to UTC string for SQLite comparison
            unlock_time_str = _to_utc_string(unlock_time)
            cursor.execute(
                """INSERT INTO lockouts (user_id, unlock_time, reason) 
                   VALUES (?, ?, ?)""",
                (user_id, unlock_time_str, reason),
            )

            conn.commit()
        finally:
            conn.close()

    def clear_expired_lockouts(self) -> int:
        """Clear expired lockout records.

        Returns:
            Number of records cleared
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM lockouts WHERE unlock_time <= CURRENT_TIMESTAMP"
            )

            conn.commit()
            count = cursor.rowcount

            return count
        finally:
            conn.close()

    def get_all_users(self) -> List[User]:
        """Get all users.

        Returns:
            List of User objects
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute("SELECT * FROM users")
            rows = cursor.fetchall()

            return [User.from_dict(dict(row)) for row in rows]
        finally:
            conn.close()

    def disable_user(self, user_id: int) -> bool:
        """Disable a user account.

        Args:
            user_id: User ID

        Returns:
            True if successful
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE users SET is_active = 0, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (user_id,),
            )

            conn.commit()
            success = cursor.rowcount > 0

            return success
        finally:
            conn.close()

    def enable_user(self, user_id: int) -> bool:
        """Enable a user account.

        Args:
            user_id: User ID

        Returns:
            True if successful
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE users SET is_active = 1, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (user_id,),
            )

            conn.commit()
            success = cursor.rowcount > 0

            return success
        finally:
            conn.close()

    def clear_lockouts_for_user(self, user_id: int) -> bool:
        """Clear active lockouts for a user.

        Args:
            user_id: User ID

        Returns:
            True if any lockouts were cleared
        """
        conn = self._get_connection()
        try:
            cursor = conn.cursor()

            cursor.execute(
                "DELETE FROM lockouts WHERE user_id = ? AND unlock_time > CURRENT_TIMESTAMP",
                (user_id,),
            )

            conn.commit()
            success = cursor.rowcount > 0

            return success
        finally:
            conn.close()
