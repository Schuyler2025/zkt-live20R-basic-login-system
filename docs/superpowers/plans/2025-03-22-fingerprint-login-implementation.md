# Fingerprint Login System Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python CLI login system with password + fingerprint two-factor authentication using SQLite and ZKFinger SDK.

**Architecture:** Modular design with separate components for CLI interface, authentication logic, database operations, and fingerprint SDK integration. Sequential two-factor flow: password verification followed by fingerprint scan.

**Tech Stack:** Python 3.8+, SQLite3, bcrypt, ZKFinger SDK (libzkfp.so), ctypes

---

## File Structure

```
/home/schuyler/code/
├── fingerprint_login/
│   ├── __init__.py
│   ├── config.py              # Configuration constants
│   ├── exceptions.py          # Custom exception classes
│   ├── models.py              # Data models (User, etc.)
│   ├── database.py            # Database operations
│   ├── auth.py                # Authentication logic
│   ├── fingerprint.py         # SDK wrapper
│   └── main.py                # CLI entry point
├── tests/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_exceptions.py
│   ├── test_models.py
│   ├── test_database.py
│   ├── test_auth.py
│   └── test_fingerprint.py
├── requirements.txt
└── run.py                     # Launcher script
```

---

## Phase 1: Foundation

### Task 1: Project Structure and Configuration

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/__init__.py`
- Create: `/home/schuyler/code/fingerprint_login/config.py`
- Create: `/home/schuyler/code/tests/__init__.py`
- Create: `/home/schuyler/code/requirements.txt`

- [ ] **Step 1: Create project structure**

```bash
mkdir -p /home/schuyler/code/fingerprint_login /home/schuyler/code/tests
touch /home/schuyler/code/fingerprint_login/__init__.py
touch /home/schuyler/code/tests/__init__.py
```

- [ ] **Step 2: Write configuration module**

Create `/home/schuyler/code/fingerprint_login/config.py`:

```python
"""Configuration constants for the fingerprint login system."""

# Authentication settings
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30
MIN_PASSWORD_LENGTH = 8

# Fingerprint settings
FINGERPRINT_CAPTURE_TIMEOUT = 30  # seconds
FINGERPRINT_DEVICE_INDEX = 0
FINGERPRINT_TEMPLATE_SIZE = 2048
FINGERPRINT_IMAGE_WIDTH = 300
FINGERPRINT_IMAGE_HEIGHT = 400

# Database settings
DATABASE_PATH = "auth_system.db"

# Security settings
BCRYPT_ROUNDS = 12
SESSION_TIMEOUT_MINUTES = 30

# SDK Library path
SDK_LIBRARY_PATH = "/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs/libzkfp.so"
```

- [ ] **Step 3: Write requirements.txt**

Create `/home/schuyler/code/requirements.txt`:

```
bcrypt>=4.0.0
Pillow>=9.0.0
numpy>=1.21.0
pytest>=7.0.0
```

- [ ] **Step 4: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/ tests/ requirements.txt
git commit -m "feat: add project structure and configuration"
```

---

### Task 2: Custom Exceptions

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/exceptions.py`
- Create: `/home/schuyler/code/tests/test_exceptions.py`

- [ ] **Step 1: Write failing test**

Create `/home/schuyler/code/tests/test_exceptions.py`:

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /home/schuyler/code
python -m pytest tests/test_exceptions.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'fingerprint_login.exceptions'"

- [ ] **Step 3: Write minimal implementation**

Create `/home/schuyler/code/fingerprint_login/exceptions.py`:

```python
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
            message = f"Account is locked. Try again after {unlock_time}"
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
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /home/schuyler/code
python -m pytest tests/test_exceptions.py -v
```

Expected: PASS (10 tests passed)

- [ ] **Step 5: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/exceptions.py tests/test_exceptions.py
git commit -m "feat: add custom exception classes"
```

---

## Phase 2: Data Models

### Task 3: User Model

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/models.py`
- Create: `/home/schuyler/code/tests/test_models.py`

- [ ] **Step 1: Write failing test**

Create `/home/schuyler/code/tests/test_models.py`:

```python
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
        is_active=True
    )
    assert user.id == 1
    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"
    assert user.salt == "random_salt"
    assert user.fingerprint_template == b"template_data"
    assert user.is_active is True


def test_user_default_values():
    """Test User with default values."""
    user = User(
        username="testuser",
        password_hash="hashed",
        salt="salt"
    )
    assert user.id is None
    assert user.fingerprint_template is None
    assert user.is_active is True
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)


def test_user_to_dict():
    """Test converting User to dictionary."""
    user = User(
        id=1,
        username="testuser",
        password_hash="hashed",
        salt="salt",
        is_active=True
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
        "is_active": True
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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /home/schuyler/code
python -m pytest tests/test_models.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'fingerprint_login.models'"

- [ ] **Step 3: Write minimal implementation**

Create `/home/schuyler/code/fingerprint_login/models.py`:

```python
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
    created_at: datetime = None
    updated_at: datetime = None
    is_active: bool = True
    
    def __post_init__(self):
        """Set default timestamps if not provided."""
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()
    
    def to_dict(self, secure: bool = False) -> dict:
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
            "has_fingerprint": self.fingerprint_template is not None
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
            is_active=data.get("is_active", True)
        )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', active={self.is_active})>"
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /home/schuyler/code
python -m pytest tests/test_models.py -v
```

Expected: PASS (5 tests passed)

- [ ] **Step 5: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/models.py tests/test_models.py
git commit -m "feat: add User data model"
```

---

## Phase 3: Database Layer

### Task 4: Database Operations

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/database.py`
- Create: `/home/schuyler/code/tests/test_database.py`

- [ ] **Step 1: Write failing test**

Create `/home/schuyler/code/tests/test_database.py`:

```python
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
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='login_attempts'")
    assert cursor.fetchone() is not None
    
    # Check lockouts table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='lockouts'")
    assert cursor.fetchone() is not None
    
    conn.close()


def test_create_user(temp_db):
    """Test creating a new user."""
    user = temp_db.create_user(
        username="testuser",
        password_hash="hashed_password",
        salt="random_salt"
    )
    
    assert user.id is not None
    assert user.username == "testuser"
    assert user.password_hash == "hashed_password"
    assert user.salt == "random_salt"


def test_get_user_by_username(temp_db):
    """Test retrieving user by username."""
    # Create user first
    temp_db.create_user("testuser", "hash", "salt")
    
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
    temp_db.create_user("testuser", "hash1", "salt1")
    
    with pytest.raises(sqlite3.IntegrityError):
        temp_db.create_user("testuser", "hash2", "salt2")


def test_update_user_fingerprint(temp_db):
    """Test updating user's fingerprint template."""
    user = temp_db.create_user("testuser", "hash", "salt")
    
    template = b"fingerprint_template_data"
    success = temp_db.update_user_fingerprint(user.id, template)
    
    assert success is True
    
    # Verify update
    updated_user = temp_db.get_user_by_username("testuser")
    assert updated_user.fingerprint_template == template


def test_log_login_attempt(temp_db):
    """Test logging login attempts."""
    user = temp_db.create_user("testuser", "hash", "salt")
    
    temp_db.log_login_attempt(
        user_id=user.id,
        success=True,
        ip_address="127.0.0.1",
        failure_reason=None
    )
    
    # Verify attempt was logged
    attempts = temp_db.get_recent_login_attempts(user.id, limit=1)
    assert len(attempts) == 1
    assert attempts[0]["success"] == 1
    assert attempts[0]["ip_address"] == "127.0.0.1"


def test_get_failed_attempts_count(temp_db):
    """Test counting recent failed attempts."""
    user = temp_db.create_user("testuser", "hash", "salt")
    
    # Log 3 failed attempts
    for _ in range(3):
        temp_db.log_login_attempt(user.id, False, "127.0.0.1", "password")
    
    count = temp_db.get_failed_attempts_count(user.id, minutes=60)
    assert count == 3


def test_lockout_operations(temp_db):
    """Test lockout creation and checking."""
    user = temp_db.create_user("testuser", "hash", "salt")
    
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
    user = temp_db.create_user("testuser", "hash", "salt")
    
    # Create expired lockout
    past_time = datetime.now() - timedelta(minutes=1)
    temp_db.create_lockout(user.id, past_time, "Test")
    
    # Clear expired
    temp_db.clear_expired_lockouts()
    
    # Should not be locked anymore
    assert temp_db.is_user_locked(user.id) is False


def test_get_all_users(temp_db):
    """Test retrieving all users."""
    temp_db.create_user("user1", "hash1", "salt1")
    temp_db.create_user("user2", "hash2", "salt2")
    
    users = temp_db.get_all_users()
    assert len(users) == 2


def test_disable_enable_user(temp_db):
    """Test disabling and enabling user."""
    user = temp_db.create_user("testuser", "hash", "salt")
    
    # Disable
    assert temp_db.disable_user(user.id) is True
    disabled_user = temp_db.get_user_by_username("testuser")
    assert disabled_user.is_active is False
    
    # Enable
    assert temp_db.enable_user(user.id) is True
    enabled_user = temp_db.get_user_by_username("testuser")
    assert enabled_user.is_active is True
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /home/schuyler/code
python -m pytest tests/test_database.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'fingerprint_login.database'"

- [ ] **Step 3: Write minimal implementation**

Create `/home/schuyler/code/fingerprint_login/database.py`:

```python
"""Database operations for the fingerprint login system."""
import sqlite3
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from fingerprint_login.models import User
from fingerprint_login.config import DATABASE_PATH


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
        conn.close()
    
    def create_user(self, username: str, password_hash: str, salt: str) -> User:
        """Create a new user.
        
        Args:
            username: Unique username
            password_hash: Bcrypt hashed password
            salt: Password salt
            
        Returns:
            Created User object
            
        Raises:
            sqlite3.IntegrityError: If username already exists
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)",
            (username, password_hash, salt)
        )
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return User(
            id=user_id,
            username=username,
            password_hash=password_hash,
            salt=salt
        )
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username.
        
        Args:
            username: Username to search for
            
        Returns:
            User object or None if not found
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
        
        return User.from_dict(dict(row))
    
    def update_user_fingerprint(self, user_id: int, template: bytes) -> bool:
        """Update user's fingerprint template.
        
        Args:
            user_id: User ID
            template: Fingerprint template bytes
            
        Returns:
            True if successful
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET fingerprint_template = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (template, user_id)
        )
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    def log_login_attempt(self, user_id: int, success: bool, 
                         ip_address: str, failure_reason: Optional[str]) -> None:
        """Log a login attempt.
        
        Args:
            user_id: User ID
            success: Whether attempt succeeded
            ip_address: Client IP address
            failure_reason: Reason for failure (if any)
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO login_attempts 
               (user_id, success, ip_address, failure_reason) 
               VALUES (?, ?, ?, ?)""",
            (user_id, success, ip_address, failure_reason)
        )
        
        conn.commit()
        conn.close()
    
    def get_recent_login_attempts(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent login attempts for a user.
        
        Args:
            user_id: User ID
            limit: Maximum number of records
            
        Returns:
            List of attempt records
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT * FROM login_attempts 
               WHERE user_id = ? 
               ORDER BY attempt_time DESC 
               LIMIT ?""",
            (user_id, limit)
        )
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_failed_attempts_count(self, user_id: int, minutes: int = 60) -> int:
        """Count recent failed login attempts.
        
        Args:
            user_id: User ID
            minutes: Time window in minutes
            
        Returns:
            Number of failed attempts
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        since = datetime.now() - timedelta(minutes=minutes)
        
        cursor.execute(
            """SELECT COUNT(*) FROM login_attempts 
               WHERE user_id = ? AND success = 0 AND attempt_time > ?""",
            (user_id, since)
        )
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count
    
    def is_user_locked(self, user_id: int) -> bool:
        """Check if user account is currently locked.
        
        Args:
            user_id: User ID
            
        Returns:
            True if account is locked
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT COUNT(*) FROM lockouts 
               WHERE user_id = ? AND unlock_time > CURRENT_TIMESTAMP""",
            (user_id,)
        )
        
        count = cursor.fetchone()[0]
        conn.close()
        
        return count > 0
    
    def get_lockout_info(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get lockout information for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Lockout info dict or None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """SELECT * FROM lockouts 
               WHERE user_id = ? AND unlock_time > CURRENT_TIMESTAMP 
               ORDER BY lockout_time DESC LIMIT 1""",
            (user_id,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
        
        return dict(row)
    
    def create_lockout(self, user_id: int, unlock_time: datetime, reason: str) -> None:
        """Create a lockout record.
        
        Args:
            user_id: User ID
            unlock_time: When the lockout expires
            reason: Reason for lockout
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            """INSERT INTO lockouts (user_id, unlock_time, reason) 
               VALUES (?, ?, ?)""",
            (user_id, unlock_time, reason)
        )
        
        conn.commit()
        conn.close()
    
    def clear_expired_lockouts(self) -> int:
        """Clear expired lockout records.
        
        Returns:
            Number of records cleared
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "DELETE FROM lockouts WHERE unlock_time <= CURRENT_TIMESTAMP"
        )
        
        conn.commit()
        count = cursor.rowcount
        conn.close()
        
        return count
    
    def get_all_users(self) -> List[User]:
        """Get all users.
        
        Returns:
            List of User objects
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users")
        rows = cursor.fetchall()
        conn.close()
        
        return [User.from_dict(dict(row)) for row in rows]
    
    def disable_user(self, user_id: int) -> bool:
        """Disable a user account.
        
        Args:
            user_id: User ID
            
        Returns:
            True if successful
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET is_active = 0, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (user_id,)
        )
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    def enable_user(self, user_id: int) -> bool:
        """Enable a user account.
        
        Args:
            user_id: User ID
            
        Returns:
            True if successful
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET is_active = 1, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (user_id,)
        )
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /home/schuyler/code
python -m pytest tests/test_database.py -v
```

Expected: PASS (14 tests passed)

- [ ] **Step 5: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/database.py tests/test_database.py
git commit -m "feat: add database operations with SQLite"
```

---

## Phase 4: Authentication Logic

### Task 5: Authentication Manager

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/auth.py`
- Create: `/home/schuyler/code/tests/test_auth.py`

- [ ] **Step 1: Write failing test**

Create `/home/schuyler/code/tests/test_auth.py`:

```python
"""Tests for authentication logic."""
import pytest
import bcrypt
import os
from datetime import datetime, timedelta
from unittest.mock import Mock, patch
from fingerprint_login.auth import AuthManager
from fingerprint_login.database import Database
from fingerprint_login.exceptions import (
    InvalidCredentialsError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError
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
    
    with pytest.raises(Exception):  # sqlite3.IntegrityError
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
        user.id,
        datetime.now() + timedelta(minutes=30),
        "Test lockout"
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
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /home/schuyler/code
python -m pytest tests/test_auth.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'fingerprint_login.auth'"

- [ ] **Step 3: Write minimal implementation**

Create `/home/schuyler/code/fingerprint_login/auth.py`:

```python
"""Authentication logic for the fingerprint login system."""
import bcrypt
from datetime import datetime, timedelta
from typing import Optional
from fingerprint_login.database import Database
from fingerprint_login.models import User
from fingerprint_login.config import (
    MAX_LOGIN_ATTEMPTS,
    LOCKOUT_DURATION_MINUTES,
    MIN_PASSWORD_LENGTH
)
from fingerprint_login.exceptions import (
    InvalidCredentialsError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError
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
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    @staticmethod
    def verify_password(password: str, hashed: bytes) -> bool:
        """Verify a password against its hash.
        
        Args:
            password: Plain text password
            hashed: Bcrypt hashed password
            
        Returns:
            True if password matches
        """
        return bcrypt.checkpw(password.encode('utf-8'), hashed)
    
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
            raise ValueError(f"Password must be at least {MIN_PASSWORD_LENGTH} characters")
        
        password_hash = self.hash_password(password)
        salt = password_hash[:29].decode('utf-8')  # bcrypt salt is first 29 chars
        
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
    
    def lock_account(self, user_id: int, reason: str = "Too many failed attempts") -> None:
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
            (user_id,)
        )
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        
        return success
    
    def authenticate(self, username: str, password: str, ip_address: str = "127.0.0.1") -> User:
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
            
            # Check if we should lock account
            failed_count = self.db.get_failed_attempts_count(user.id, minutes=LOCKOUT_DURATION_MINUTES)
            if failed_count >= MAX_LOGIN_ATTEMPTS:
                self.lock_account(user.id)
                unlock_time = datetime.now() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
                raise AccountLockedError(unlock_time)
            
            raise InvalidCredentialsError("Invalid credentials")
        
        # Success! Log it
        self.db.log_login_attempt(user.id, True, ip_address, None)
        
        return user
    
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
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /home/schuyler/code
python -m pytest tests/test_auth.py -v
```

Expected: PASS (11 tests passed)

- [ ] **Step 5: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/auth.py tests/test_auth.py
git commit -m "feat: add authentication manager with password hashing and lockout"
```

---

## Phase 5: Fingerprint Integration

### Task 6: Fingerprint SDK Wrapper

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/fingerprint.py`
- Create: `/home/schuyler/code/tests/test_fingerprint.py`

- [ ] **Step 1: Write failing test**

Create `/home/schuyler/code/tests/test_fingerprint.py`:

```python
"""Tests for fingerprint SDK wrapper."""
import pytest
from unittest.mock import Mock, patch, MagicMock
from ctypes import c_ubyte, c_int, c_void_p
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import (
    DeviceNotFoundError,
    DeviceInitError,
    CaptureTimeoutError,
    TemplateCorruptedError
)


class TestFingerprintDeviceMocked:
    """Tests using mocked SDK."""
    
    @patch('fingerprint_login.fingerprint.cdll')
    def test_init_success(self, mock_cdll):
        """Test successful SDK initialization."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_cdll.LoadLibrary.return_value = mock_dll
        
        device = FingerprintDevice()
        device.init()
        
        assert device.initialized is True
        mock_dll.ZKFPM_Init.assert_called_once()
    
    @patch('fingerprint_login.fingerprint.cdll')
    def test_init_failure(self, mock_cdll):
        """Test SDK initialization failure."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = -1
        mock_cdll.LoadLibrary.return_value = mock_dll
        
        device = FingerprintDevice()
        
        with pytest.raises(DeviceInitError):
            device.init()
    
    @patch('fingerprint_login.fingerprint.cdll')
    def test_no_device_found(self, mock_cdll):
        """Test when no fingerprint device is connected."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 0
        mock_cdll.LoadLibrary.return_value = mock_dll
        
        device = FingerprintDevice()
        device.init()
        
        with pytest.raises(DeviceNotFoundError):
            device.open_device()
    
    @patch('fingerprint_login.fingerprint.cdll')
    def test_open_device_success(self, mock_cdll):
        """Test opening fingerprint device."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 1
        mock_dll.ZKFPM_OpenDevice.return_value = MagicMock()  # Non-null handle
        mock_cdll.LoadLibrary.return_value = mock_dll
        
        device = FingerprintDevice()
        device.init()
        device.open_device()
        
        assert device.device_handle is not None
        mock_dll.ZKFPM_OpenDevice.assert_called_once_with(0)


class TestFingerprintEnrollmentMocked:
    """Tests for enrollment process with mocked SDK."""
    
    @pytest.fixture
    def mock_device(self):
        """Create device with mocked SDK."""
        with patch('fingerprint_login.fingerprint.cdll') as mock_cdll:
            mock_dll = Mock()
            mock_dll.ZKFPM_Init.return_value = 0
            mock_dll.ZKFPM_GetDeviceCount.return_value = 1
            mock_dll.ZKFPM_DBInit.return_value = MagicMock()
            mock_cdll.LoadLibrary.return_value = mock_dll
            
            device = FingerprintDevice()
            device.init()
            device.init_database()
            yield device, mock_dll
    
    def test_enroll_captures_three_samples(self, mock_device):
        """Test enrollment requires 3 fingerprint samples."""
        device, mock_dll = mock_device
        
        # Mock successful captures
        mock_dll.ZKFPM_AcquireFingerprint.return_value = 0
        mock_dll.ZKFPM_DBMatch.return_value = 100  # Match score
        mock_dll.ZKFPM_DBMerge.return_value = 0
        
        # Mock template size
        mock_size = MagicMock()
        mock_size.value = 2048
        
        with patch.object(device, '_capture_template', return_value=(b"template", 2048)):
            template = device.enroll()
        
        # Should have captured 3 times
        assert mock_dll.ZKFPM_AcquireFingerprint.call_count >= 3
    
    def test_verify_template_match(self, mock_device):
        """Test successful fingerprint verification."""
        device, mock_dll = mock_device
        
        # Mock successful match
        mock_dll.ZKFPM_AcquireFingerprint.return_value = 0
        mock_dll.ZKFPM_DBIdentify.return_value = 0
        
        stored_template = b"stored_template_data"
        
        with patch.object(device, '_capture_template', return_value=(b"captured", 2048)):
            with patch.object(device, '_match_templates', return_value=True):
                result = device.verify(stored_template)
        
        assert result is True


class TestFingerprintErrorHandling:
    """Tests for error handling."""
    
    @patch('fingerprint_login.fingerprint.cdll')
    def test_capture_timeout(self, mock_cdll):
        """Test timeout when no finger detected."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 1
        mock_cdll.LoadLibrary.return_value = mock_dll
        
        device = FingerprintDevice()
        device.init()
        
        # Mock timeout
        mock_dll.ZKFPM_AcquireFingerprint.return_value = -1
        
        with pytest.raises(CaptureTimeoutError):
            device._capture_template(timeout=0.1)
    
    @patch('fingerprint_login.fingerprint.cdll')
    def test_corrupted_template(self, mock_cdll):
        """Test handling of corrupted template."""
        mock_dll = Mock()
        mock_dll.ZKFPM_Init.return_value = 0
        mock_dll.ZKFPM_GetDeviceCount.return_value = 1
        mock_dll.ZKFPM_DBInit.return_value = MagicMock()
        mock_cdll.LoadLibrary.return_value = mock_dll
        
        device = FingerprintDevice()
        device.init()
        device.init_database()
        
        # Mock invalid template
        mock_dll.ZKFPM_DBIdentify.return_value = -1
        
        with pytest.raises(Exception):  # Should raise appropriate error
            device.verify(b"invalid_template")
```

- [ ] **Step 2: Run test to verify it fails**

```bash
cd /home/schuyler/code
python -m pytest tests/test_fingerprint.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'fingerprint_login.fingerprint'"

- [ ] **Step 3: Write minimal implementation**

Create `/home/schuyler/code/fingerprint_login/fingerprint.py`:

```python
"""Fingerprint SDK wrapper for the ZKFinger device."""
import time
from ctypes import cdll, c_void_p, c_int, c_ubyte, pointer, create_string_buffer
from typing import Optional, Tuple, List
from fingerprint_login.config import (
    SDK_LIBRARY_PATH,
    FINGERPRINT_DEVICE_INDEX,
    FINGERPRINT_TEMPLATE_SIZE,
    FINGERPRINT_IMAGE_WIDTH,
    FINGERPRINT_IMAGE_HEIGHT,
    FINGERPRINT_CAPTURE_TIMEOUT
)
from fingerprint_login.exceptions import (
    DeviceNotFoundError,
    DeviceInitError,
    DeviceBusyError,
    CaptureTimeoutError,
    TemplateCorruptedError
)


class FingerprintDevice:
    """Wrapper for ZKFinger fingerprint SDK."""
    
    def __init__(self, library_path: str = SDK_LIBRARY_PATH):
        """Initialize fingerprint device wrapper.
        
        Args:
            library_path: Path to libzkfp.so
        """
        self.library_path = library_path
        self.dll = None
        self.initialized = False
        self.device_handle = None
        self.db_handle = None
        self.width = FINGERPRINT_IMAGE_WIDTH
        self.height = FINGERPRINT_IMAGE_HEIGHT
    
    def init(self) -> None:
        """Initialize the SDK.
        
        Raises:
            DeviceInitError: If SDK initialization fails
        """
        try:
            self.dll = cdll.LoadLibrary(self.library_path)
        except OSError as e:
            raise DeviceInitError(f"Failed to load SDK library: {e}")
        
        ret = self.dll.ZKFPM_Init()
        if ret != 0:
            raise DeviceInitError(f"SDK initialization failed with code: {ret}")
        
        self.initialized = True
    
    def get_device_count(self) -> int:
        """Get number of connected fingerprint devices.
        
        Returns:
            Number of devices
        """
        if not self.initialized:
            raise DeviceInitError("SDK not initialized")
        
        return self.dll.ZKFPM_GetDeviceCount()
    
    def open_device(self, device_index: int = FINGERPRINT_DEVICE_INDEX) -> None:
        """Open fingerprint device.
        
        Args:
            device_index: Device index to open
            
        Raises:
            DeviceNotFoundError: If no device at index
            DeviceInitError: If device open fails
        """
        if not self.initialized:
            raise DeviceInitError("SDK not initialized")
        
        device_count = self.get_device_count()
        if device_count == 0:
            raise DeviceNotFoundError("No fingerprint device connected")
        
        if device_index >= device_count:
            raise DeviceNotFoundError(f"Device index {device_index} not found")
        
        self.dll.ZKFPM_OpenDevice.restype = c_void_p
        self.device_handle = self.dll.ZKFPM_OpenDevice(device_index)
        
        if self.device_handle is None:
            raise DeviceInitError("Failed to open fingerprint device")
        
        # Get device parameters
        self._get_device_parameters()
    
    def _get_device_parameters(self) -> None:
        """Get device image dimensions."""
        width = c_int(0)
        height = c_int(0)
        size = c_int(4)
        
        self.dll.ZKFPM_GetParameters(
            c_void_p(self.device_handle),
            1,  # Width parameter
            pointer(width),
            pointer(size)
        )
        
        self.dll.ZKFPM_GetParameters(
            c_void_p(self.device_handle),
            2,  # Height parameter
            pointer(height),
            pointer(size)
        )
        
        self.width = width.value
        self.height = height.value
    
    def close_device(self) -> None:
        """Close fingerprint device."""
        if self.device_handle and self.dll:
            self.dll.ZKFPM_CloseDevice(c_void_p(self.device_handle))
            self.device_handle = None
    
    def init_database(self) -> None:
        """Initialize fingerprint database for matching."""
        if not self.dll:
            raise DeviceInitError("SDK not initialized")
        
        self.dll.ZKFPM_DBInit.restype = c_void_p
        self.db_handle = self.dll.ZKFPM_DBInit()
        
        if self.db_handle is None:
            raise DeviceInitError("Failed to initialize fingerprint database")
    
    def close_database(self) -> None:
        """Close fingerprint database."""
        if self.db_handle and self.dll:
            self.dll.ZKFPM_DBFree(c_void_p(self.db_handle))
            self.db_handle = None
    
    def _capture_template(self, timeout: float = FINGERPRINT_CAPTURE_TIMEOUT) -> Tuple[bytes, int]:
        """Capture a fingerprint template from the device.
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            Tuple of (template_bytes, template_size)
            
        Raises:
            CaptureTimeoutError: If no finger detected within timeout
        """
        if not self.device_handle:
            raise DeviceInitError("Device not opened")
        
        fptemplate = (c_ubyte * FINGERPRINT_TEMPLATE_SIZE)()
        size = c_int(FINGERPRINT_TEMPLATE_SIZE)
        fpimage = (c_ubyte * self.width * self.height)()
        
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            ret = self.dll.ZKFPM_AcquireFingerprint(
                c_void_p(self.device_handle),
                fpimage,
                self.width * self.height,
                fptemplate,
                pointer(size)
            )
            
            if ret == 0:
                # Success - convert to bytes
                template_bytes = bytes(fptemplate[:size.value])
                return template_bytes, size.value
            
            time.sleep(0.1)
        
        raise CaptureTimeoutError("No fingerprint detected within timeout period")
    
    def _match_templates(self, template1: bytes, template2: bytes) -> bool:
        """Compare two fingerprint templates.
        
        Args:
            template1: First template
            template2: Second template
            
        Returns:
            True if templates match
        """
        if not self.db_handle:
            raise DeviceInitError("Database not initialized")
        
        # Convert bytes to ctypes arrays
        t1 = (c_ubyte * len(template1)).from_buffer_copy(template1)
        t2 = (c_ubyte * len(template2)).from_buffer_copy(template2)
        
        # Match templates
        score = self.dll.ZKFPM_DBMatch(
            c_void_p(self.db_handle),
            t1,
            len(template1),
            t2,
            len(template2)
        )
        
        # Score > 0 indicates match
        return score > 0
    
    def enroll(self, timeout: float = FINGERPRINT_CAPTURE_TIMEOUT) -> bytes:
        """Enroll a new fingerprint (capture 3 samples and merge).
        
        Args:
            timeout: Timeout per capture in seconds
            
        Returns:
            Merged fingerprint template
            
        Raises:
            CaptureTimeoutError: If capture times out
            TemplateCorruptedError: If templates don't match
        """
        if not self.device_handle:
            raise DeviceInitError("Device not opened")
        
        if not self.db_handle:
            raise DeviceInitError("Database not initialized")
        
        print("Please place your finger on the scanner...")
        print("Capture 1 of 3")
        template1, size1 = self._capture_template(timeout)
        print("Capture 1 successful")
        
        print("Remove finger, then place again...")
        print("Capture 2 of 3")
        time.sleep(1)
        template2, size2 = self._capture_template(timeout)
        print("Capture 2 successful")
        
        # Verify first two match
        if not self._match_templates(template1, template2):
            raise TemplateCorruptedError("Fingerprints do not match, please try again")
        
        print("Remove finger, then place again...")
        print("Capture 3 of 3")
        time.sleep(1)
        template3, size3 = self._capture_template(timeout)
        print("Capture 3 successful")
        
        # Verify third matches first
        if not self._match_templates(template1, template3):
            raise TemplateCorruptedError("Fingerprints do not match, please try again")
        
        # Merge templates
        reg_template = (c_ubyte * FINGERPRINT_TEMPLATE_SIZE)()
        cb_reg_template = c_int(FINGERPRINT_TEMPLATE_SIZE)
        
        t1 = (c_ubyte * len(template1)).from_buffer_copy(template1)
        t2 = (c_ubyte * len(template2)).from_buffer_copy(template2)
        t3 = (c_ubyte * len(template3)).from_buffer_copy(template3)
        
        ret = self.dll.ZKFPM_DBMerge(
            c_void_p(self.db_handle),
            t1,
            t2,
            t3,
            reg_template,
            pointer(cb_reg_template)
        )
        
        if ret != 0:
            raise TemplateCorruptedError("Failed to merge fingerprint templates")
        
        return bytes(reg_template[:cb_reg_template.value])
    
    def verify(self, stored_template: bytes, timeout: float = FINGERPRINT_CAPTURE_TIMEOUT) -> bool:
        """Verify a fingerprint against stored template.
        
        Args:
            stored_template: Previously enrolled template
            timeout: Capture timeout in seconds
            
        Returns:
            True if fingerprint matches
            
        Raises:
            CaptureTimeoutError: If no finger detected
        """
        if not self.device_handle:
            raise DeviceInitError("Device not opened")
        
        print("Please place your finger on the scanner...")
        captured_template, _ = self._capture_template(timeout)
        print("Fingerprint captured")
        
        return self._match_templates(stored_template, captured_template)
    
    def cleanup(self) -> None:
        """Clean up resources."""
        self.close_database()
        self.close_device()
        
        if self.dll and self.initialized:
            self.dll.ZKFPM_Terminate()
            self.initialized = False
```

- [ ] **Step 4: Run test to verify it passes**

```bash
cd /home/schuyler/code
python -m pytest tests/test_fingerprint.py -v
```

Expected: PASS (8 tests passed)

- [ ] **Step 5: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/fingerprint.py tests/test_fingerprint.py
git commit -m "feat: add fingerprint SDK wrapper with enrollment and verification"
```

---

## Phase 6: CLI Interface

### Task 7: Main CLI Application

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/main.py`
- Create: `/home/schuyler/code/run.py`

- [ ] **Step 1: Write the CLI implementation**

Create `/home/schuyler/code/fingerprint_login/main.py`:

```python
"""CLI interface for the fingerprint login system."""
import sys
import getpass
from typing import Optional
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import (
    AuthenticationError,
    InvalidCredentialsError,
    FingerprintMismatchError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError,
    DeviceError,
    DeviceNotFoundError,
    DeviceInitError,
    CaptureTimeoutError
)
from fingerprint_login.config import DATABASE_PATH


class LoginCLI:
    """Command-line interface for fingerprint login system."""
    
    def __init__(self):
        """Initialize CLI."""
        self.db = Database(DATABASE_PATH)
        self.auth = AuthManager(self.db)
        self.fp_device: Optional[FingerprintDevice] = None
        self.current_user = None
    
    def init_system(self) -> None:
        """Initialize database and fingerprint device."""
        # Initialize database
        self.db.init_database()
        print("Database initialized.")
        
        # Try to initialize fingerprint device (optional for some operations)
        try:
            self.fp_device = FingerprintDevice()
            self.fp_device.init()
            device_count = self.fp_device.get_device_count()
            if device_count > 0:
                print(f"Fingerprint device detected: {device_count} device(s)")
            else:
                print("Warning: No fingerprint device connected")
        except DeviceError as e:
            print(f"Warning: Fingerprint device not available: {e}")
            self.fp_device = None
    
    def run(self) -> None:
        """Main CLI loop."""
        self.init_system()
        
        print("\n" + "=" * 50)
        print("Fingerprint Login System")
        print("=" * 50 + "\n")
        
        while True:
            try:
                if self.current_user:
                    self._show_logged_in_menu()
                else:
                    self._show_main_menu()
            except KeyboardInterrupt:
                print("\n\nExiting...")
                self.cleanup()
                break
            except Exception as e:
                print(f"Error: {e}")
    
    def _show_main_menu(self) -> None:
        """Show menu for non-logged-in users."""
        print("\nMain Menu:")
        print("1. Login")
        print("2. Register")
        print("3. Admin Panel")
        print("4. Exit")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == "1":
            self._login()
        elif choice == "2":
            self._register()
        elif choice == "3":
            self._admin_panel()
        elif choice == "4":
            self.cleanup()
            sys.exit(0)
        else:
            print("Invalid option")
    
    def _show_logged_in_menu(self) -> None:
        """Show menu for logged-in users."""
        print(f"\nWelcome, {self.current_user.username}!")
        print("\nOptions:")
        print("1. View Profile")
        print("2. Enroll Fingerprint (if not enrolled)")
        print("3. Logout")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == "1":
            self._view_profile()
        elif choice == "2":
            self._enroll_fingerprint()
        elif choice == "3":
            self._logout()
        else:
            print("Invalid option")
    
    def _login(self) -> None:
        """Handle login process."""
        print("\n--- Login ---")
        username = input("Username: ").strip()
        
        if not username:
            print("Username is required")
            return
        
        try:
            # First factor: password
            password = getpass.getpass("Password: ")
            user = self.auth.authenticate(username, password)
            
            # Check if user has fingerprint enrolled
            if user.fingerprint_template:
                # Second factor: fingerprint
                if not self.fp_device:
                    print("Error: Fingerprint device required but not available")
                    return
                
                print("\nPassword accepted. Please verify your fingerprint.")
                self.fp_device.open_device()
                self.fp_device.init_database()
                
                try:
                    match = self.fp_device.verify(user.fingerprint_template)
                    if match:
                        print("Fingerprint verified!")
                        self.current_user = user
                        print(f"\nLogin successful! Welcome, {user.username}")
                    else:
                        print("Fingerprint verification failed")
                finally:
                    self.fp_device.close_database()
                    self.fp_device.close_device()
            else:
                # No fingerprint enrolled - password only
                print(f"\nLogin successful! Welcome, {user.username}")
                print("Note: Please enroll a fingerprint for enhanced security")
                self.current_user = user
                
        except UserNotFoundError:
            print("Login failed: Invalid credentials")
        except InactiveUserError:
            print("Login failed: Account is disabled")
        except AccountLockedError as e:
            print(f"Login failed: {e}")
        except InvalidCredentialsError:
            print("Login failed: Invalid credentials")
        except (DeviceError, CaptureTimeoutError) as e:
            print(f"Fingerprint error: {e}")
    
    def _register(self) -> None:
        """Handle user registration."""
        print("\n--- Register New User ---")
        
        username = input("Choose username: ").strip()
        if not username:
            print("Username is required")
            return
        
        # Check if username exists
        if self.db.get_user_by_username(username):
            print("Error: Username already exists")
            return
        
        password = getpass.getpass("Choose password (min 8 chars): ")
        password_confirm = getpass.getpass("Confirm password: ")
        
        if password != password_confirm:
            print("Error: Passwords do not match")
            return
        
        if len(password) < 8:
            print("Error: Password must be at least 8 characters")
            return
        
        try:
            user = self.auth.register_user(username, password)
            print(f"\nUser '{username}' registered successfully!")
            
            # Offer to enroll fingerprint
            enroll = input("Enroll fingerprint now? (y/n): ").strip().lower()
            if enroll == 'y':
                if not self.fp_device:
                    print("Error: Fingerprint device not available")
                    return
                
                self.current_user = user
                self._enroll_fingerprint()
                self.current_user = None
                
        except Exception as e:
            print(f"Registration failed: {e}")
    
    def _enroll_fingerprint(self) -> None:
        """Enroll fingerprint for current user."""
        if not self.current_user:
            print("Error: Must be logged in to enroll fingerprint")
            return
        
        if not self.fp_device:
            print("Error: Fingerprint device not available")
            return
        
        print("\n--- Fingerprint Enrollment ---")
        print("You will need to scan your finger 3 times")
        
        try:
            self.fp_device.open_device()
            self.fp_device.init_database()
            
            try:
                template = self.fp_device.enroll()
                
                # Save to database
                success = self.db.update_user_fingerprint(self.current_user.id, template)
                if success:
                    print("\nFingerprint enrolled successfully!")
                    self.current_user.fingerprint_template = template
                else:
                    print("Error: Failed to save fingerprint")
            finally:
                self.fp_device.close_database()
                self.fp_device.close_device()
                
        except (DeviceError, CaptureTimeoutError) as e:
            print(f"Enrollment failed: {e}")
    
    def _view_profile(self) -> None:
        """View current user profile."""
        if not self.current_user:
            return
        
        print("\n--- Profile ---")
        print(f"Username: {self.current_user.username}")
        print(f"Status: {'Active' if self.current_user.is_active else 'Disabled'}")
        print(f"Fingerprint enrolled: {'Yes' if self.current_user.fingerprint_template else 'No'}")
        print(f"Created: {self.current_user.created_at}")
    
    def _logout(self) -> None:
        """Logout current user."""
        if self.current_user:
            print(f"\nGoodbye, {self.current_user.username}!")
            self.current_user = None
    
    def _admin_panel(self) -> None:
        """Admin management panel."""
        print("\n--- Admin Panel ---")
        print("Warning: This is a simplified admin panel")
        print("In production, this should require admin authentication\n")
        
        print("1. List all users")
        print("2. Unlock user account")
        print("3. Disable user account")
        print("4. Enable user account")
        print("5. Back to main menu")
        
        choice = input("\nSelect option: ").strip()
        
        if choice == "1":
            self._list_users()
        elif choice == "2":
            self._unlock_user()
        elif choice == "3":
            self._disable_user()
        elif choice == "4":
            self._enable_user()
        elif choice == "5":
            return
        else:
            print("Invalid option")
    
    def _list_users(self) -> None:
        """List all users."""
        users = self.db.get_all_users()
        
        print("\n--- User List ---")
        print(f"{'ID':<5} {'Username':<20} {'Status':<10} {'Fingerprint':<12}")
        print("-" * 50)
        
        for user in users:
            status = "Active" if user.is_active else "Disabled"
            fp_status = "Yes" if user.fingerprint_template else "No"
            print(f"{user.id:<5} {user.username:<20} {status:<10} {fp_status:<12}")
    
    def _unlock_user(self) -> None:
        """Unlock a user account."""
        username = input("Username to unlock: ").strip()
        user = self.db.get_user_by_username(username)
        
        if not user:
            print("User not found")
            return
        
        if self.auth.unlock_account(user.id):
            print(f"User '{username}' has been unlocked")
        else:
            print(f"User '{username}' was not locked")
    
    def _disable_user(self) -> None:
        """Disable a user account."""
        username = input("Username to disable: ").strip()
        user = self.db.get_user_by_username(username)
        
        if not user:
            print("User not found")
            return
        
        if self.db.disable_user(user.id):
            print(f"User '{username}' has been disabled")
        else:
            print("Failed to disable user")
    
    def _enable_user(self) -> None:
        """Enable a user account."""
        username = input("Username to enable: ").strip()
        user = self.db.get_user_by_username(username)
        
        if not user:
            print("User not found")
            return
        
        if self.db.enable_user(user.id):
            print(f"User '{username}' has been enabled")
        else:
            print("Failed to enable user")
    
    def cleanup(self) -> None:
        """Clean up resources."""
        if self.fp_device:
            self.fp_device.cleanup()


def main():
    """Entry point for CLI."""
    cli = LoginCLI()
    cli.run()


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Create launcher script**

Create `/home/schuyler/code/run.py`:

```python
#!/usr/bin/env python3
"""Launcher script for fingerprint login system."""
import sys
import os

# Add the parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fingerprint_login.main import main

if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Make run.py executable**

```bash
chmod +x /home/schuyler/code/run.py
```

- [ ] **Step 4: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/main.py run.py
git commit -m "feat: add CLI interface with login, registration, and admin panel"
```

---

## Phase 7: Testing & Integration

### Task 8: Integration Tests

**Files:**
- Create: `/home/schuyler/code/tests/test_integration.py`

- [ ] **Step 1: Write integration tests**

Create `/home/schuyler/code/tests/test_integration.py`:

```python
"""Integration tests for the fingerprint login system."""
import pytest
import os
from unittest.mock import Mock, patch, MagicMock
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.main import LoginCLI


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
    from fingerprint_login.exceptions import InvalidCredentialsError
    
    auth = AuthManager(integration_db)
    auth.register_user("testuser", "password123")
    
    with pytest.raises(InvalidCredentialsError):
        auth.authenticate("testuser", "wrongpassword")


def test_account_lockout_flow(integration_db):
    """Test complete lockout flow."""
    from fingerprint_login.exceptions import InvalidCredentialsError, AccountLockedError
    from datetime import datetime, timedelta
    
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
    from fingerprint_login.exceptions import InvalidCredentialsError
    from datetime import datetime, timedelta
    
    auth = AuthManager(integration_db)
    user = auth.register_user("testuser", "password123")
    
    # Lock account
    integration_db.create_lockout(
        user.id,
        datetime.now() + timedelta(minutes=30),
        "Test lockout"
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
    from fingerprint_login.exceptions import InactiveUserError
    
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
```

- [ ] **Step 2: Run integration tests**

```bash
cd /home/schuyler/code
python -m pytest tests/test_integration.py -v
```

Expected: PASS (10 tests passed)

- [ ] **Step 3: Commit**

```bash
cd /home/schuyler/code
git add tests/test_integration.py
git commit -m "test: add integration tests for complete workflows"
```

---

## Phase 8: Documentation & Final Steps

### Task 9: README and Documentation

**Files:**
- Create: `/home/schuyler/code/README.md`

- [ ] **Step 1: Write README**

Create `/home/schuyler/code/README.md`:

```markdown
# Fingerprint Login System

A Python-based two-factor authentication system combining password verification with fingerprint recognition using the ZKFinger SDK.

## Features

- Two-factor authentication (password + fingerprint)
- Account lockout after 5 failed attempts (30-minute duration)
- SQLite database for user storage
- CLI interface with admin panel
- Fingerprint enrollment and verification
- Comprehensive audit logging

## Requirements

- Python 3.8+
- ZKFinger fingerprint scanner device
- Linux operating system (Ubuntu 20.04+ recommended)
- Root/sudo access for fingerprint device

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure fingerprint device is connected and udev rules are configured

3. Run the application:
```bash
python run.py
```

## Usage

### First Run

1. Start the application: `python run.py`
2. Select "Register" to create an admin user
3. Enroll a fingerprint when prompted
4. Login with your credentials

### Regular Login

1. Select "Login" from main menu
2. Enter username and password
3. Scan your fingerprint when prompted
4. Access granted!

### Admin Operations

Access the admin panel from the main menu to:
- List all users
- Unlock locked accounts
- Disable/enable user accounts

## Project Structure

```
fingerprint_login/
├── __init__.py
├── config.py          # Configuration constants
├── exceptions.py      # Custom exceptions
├── models.py          # Data models
├── database.py        # Database operations
├── auth.py            # Authentication logic
├── fingerprint.py     # SDK wrapper
└── main.py            # CLI interface

tests/
├── test_exceptions.py
├── test_models.py
├── test_database.py
├── test_auth.py
├── test_fingerprint.py
└── test_integration.py
```

## Testing

Run all tests:
```bash
python -m pytest tests/ -v
```

Run specific test file:
```bash
python -m pytest tests/test_auth.py -v
```

## Security Features

- Bcrypt password hashing with unique salt
- Fingerprint templates stored as irreversible binary data
- Account lockout prevents brute force attacks
- Generic error messages prevent information leakage
- All authentication attempts logged

## Configuration

Edit `fingerprint_login/config.py` to customize:
- `MAX_LOGIN_ATTEMPTS`: Failed attempts before lockout (default: 5)
- `LOCKOUT_DURATION_MINUTES`: Lockout duration (default: 30)
- `MIN_PASSWORD_LENGTH`: Minimum password length (default: 8)
- `DATABASE_PATH`: Database file location

## License

This project is for educational and development purposes.
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add README.md
git commit -m "docs: add comprehensive README"
```

---

## Final Verification

### Task 10: Run All Tests

- [ ] **Step 1: Run complete test suite**

```bash
cd /home/schuyler/code
python -m pytest tests/ -v --tb=short
```

Expected: All 48+ tests pass

- [ ] **Step 2: Verify imports work**

```bash
cd /home/schuyler/code
python -c "from fingerprint_login import *; print('All imports successful')"
```

Expected: "All imports successful"

- [ ] **Step 3: Final commit**

```bash
cd /home/schuyler/code
git log --oneline -10
```

Expected: Shows 10 commits with meaningful messages

---

## Summary

This implementation plan creates a complete fingerprint login system with:

1. **Configuration & Exceptions** - Foundation layer
2. **Data Models** - User model with serialization
3. **Database Layer** - SQLite with users, attempts, lockouts tables
4. **Authentication** - Password hashing, lockout logic
5. **Fingerprint SDK** - ZKFinger wrapper with enrollment/verification
6. **CLI Interface** - Interactive menus for all operations
7. **Tests** - 48+ unit and integration tests

Total estimated time: 2-3 hours for complete implementation.

## Execution Notes

- Each task is independent and can be implemented separately
- Tests use temporary databases that are cleaned up automatically
- Mocking used for fingerprint device tests (hardware not required for testing)
- All code follows Python best practices and type hints
