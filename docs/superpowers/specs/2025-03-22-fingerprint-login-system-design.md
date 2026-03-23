# Fingerprint Login System Design Document

**Date:** 2025-03-22  
**Status:** Approved  
**Approach:** Sequential Two-Factor Authentication (Password + Fingerprint)

## 1. Overview

This document describes a Python-based login system that combines password authentication with fingerprint verification using the ZKFinger SDK.

### 1.1 Requirements
- Password-based authentication with bcrypt hashing
- Fingerprint verification using ZKFinger SDK
- Account lockout after 5 failed attempts (30-minute duration)
- SQLite database for user storage
- CLI interface for user interaction

### 1.2 Scope
- User registration with password and fingerprint enrollment
- Two-factor login (password first, then fingerprint)
- Account lockout management
- Admin functions for user management

## 2. Architecture

### 2.1 System Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│   CLI Interface │────▶│  Auth Manager    │────▶│   Database      │
│   (main.py)     │     │  (auth.py)       │     │   (SQLite)      │
└─────────────────┘     └──────────────────┘     └─────────────────┘
                               │
                               ▼
                        ┌──────────────────┐
                        │  Fingerprint     │
                        │  SDK Wrapper     │
                        │  (fingerprint.py)│
                        └──────────────────┘
```

### 2.2 Component Responsibilities

- **main.py**: CLI interface, handles user input/output, command routing
- **auth.py**: Core authentication logic, password verification, attempt tracking, lockout management
- **fingerprint.py**: Wrapper around ZKFinger SDK, handles device initialization, capture, and matching
- **database.py**: SQLite operations, user CRUD, session management
- **models.py**: Data models (User, LoginAttempt, Lockout)
- **exceptions.py**: Custom exception classes for error handling
- **config.py**: Configuration constants (MAX_ATTEMPTS, LOCKOUT_DURATION, etc.)

## 3. Database Schema

### 3.1 Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    fingerprint_template BLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT 1
);
```

### 3.2 Login Attempts Table
```sql
CREATE TABLE login_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    attempt_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN,
    ip_address TEXT,
    failure_reason TEXT
);
```

### 3.3 Lockouts Table
```sql
CREATE TABLE lockouts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    lockout_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    unlock_time TIMESTAMP,
    reason TEXT
);
```

## 4. Authentication Flow

### 4.1 Login Process

```
START
  │
  ▼
┌─────────────────────┐
│ Enter username      │
└──────────┬──────────┘
           ▼
┌─────────────────────┐
│ Check if locked out │
│ (MAX_ATTEMPTS = 5)  │
└──────────┬──────────┘
           ▼
    ┌──────┴──────┐
    │             │
 LOCKED        NOT LOCKED
    │             │
    ▼             ▼
┌─────────┐   ┌─────────────────┐
│ Reject  │   │ Enter password  │
│ + log   │   └────────┬────────┘
└─────────┘            ▼
                ┌─────────────────┐
                │ Verify password │
                └────────┬────────┘
                         ▼
                  ┌──────┴──────┐
                  │             │
              WRONG         CORRECT
                  │             │
                  ▼             ▼
            ┌─────────┐   ┌─────────────────┐
            │ Log     │   │ Scan fingerprint│
            │ attempt │   └────────┬────────┘
            │ +1      │            ▼
            └─────────┘      ┌─────────────────┐
                             │ Verify against  │
                             │ stored template │
                             └────────┬────────┘
                                      ▼
                               ┌──────┴──────┐
                               │             │
                           NO MATCH      MATCH
                               │             │
                               ▼             ▼
                         ┌─────────┐   ┌─────────┐
                         │ Log     │   │ SUCCESS │
                         │ attempt │   │ Grant   │
                         │ +1      │   │ access  │
                         └─────────┘   └─────────┘
```

### 4.2 Lockout Rules
- Maximum 5 consecutive failed attempts
- Lockout duration: 30 minutes
- Lockout applies per-user account
- Successful login resets failure counter
- Manual unlock available via admin command

## 5. Fingerprint Integration

### 5.1 SDK Integration
- Uses ZKFinger SDK via ctypes bindings
- Loads `libzkfp.so` shared library
- Device initialization and cleanup on startup/shutdown
- Template extraction and matching operations

### 5.2 Enrollment Process
1. Initialize fingerprint device
2. Capture 3 fingerprint samples
3. Verify samples match each other
4. Merge samples into single template
5. Store template in database as BLOB

### 5.3 Verification Process
1. Capture fingerprint from scanner
2. Extract template from captured image
3. Compare against stored template using SDK matching
4. Return match result with confidence score

## 6. Security Considerations

### 6.1 Password Security
- Passwords hashed using bcrypt with unique salt
- Minimum password complexity requirements (configurable)
- Passwords never stored in plain text
- Salt stored alongside hash in database

### 6.2 Fingerprint Security
- Fingerprint templates stored as binary BLOBs
- Templates are irreversible (cannot reconstruct fingerprint image)
- Secure memory handling - clear sensitive data after use
- Device access limited to authorized processes

### 6.3 Authentication Security
- Generic error messages (never reveal which factor failed)
- Account lockout prevents brute force attacks
- All attempts logged with timestamp and IP
- Rate limiting per IP address (configurable)
- Session timeout after inactivity (configurable)

## 7. Error Handling

### 7.1 Fingerprint Device Errors

| Error | Cause | Response |
|-------|-------|----------|
| DeviceNotFoundError | No scanner connected | Prompt to check connection |
| DeviceBusyError | Scanner in use | Wait and retry |
| CaptureTimeoutError | No finger detected | Allow retry with timeout |
| TemplateCorruptedError | Invalid stored template | Require re-registration |
| DeviceInitError | SDK initialization failed | Exit with error message |

### 7.2 Authentication Errors

| Error | Cause | Response |
|-------|-------|----------|
| InvalidCredentialsError | Wrong password | Increment counter, generic message |
| FingerprintMismatchError | Wrong fingerprint | Increment counter, allow retry |
| AccountLockedError | Too many failures | Show lockout time remaining |
| InactiveUserError | User disabled | Reject with generic message |
| UserNotFoundError | Username doesn't exist | Generic "invalid credentials" message |

## 8. CLI Commands

### 8.1 User Commands
```
login                 - Start login process
register              - Register new user with password and fingerprint
logout                - End current session
```

### 8.2 Admin Commands
```
admin unlock <user>   - Manually unlock a user account
admin list            - List all users
admin disable <user>  - Disable user account
admin enable <user>   - Enable user account
admin reset-fp <user> - Reset user's fingerprint (requires re-enrollment)
```

### 8.3 System Commands
```
status                - Show system status (device connected, etc.)
help                  - Show help message
exit                  - Exit application
```

## 9. Configuration

### 9.1 Constants (config.py)
```python
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30
FINGERPRINT_CAPTURE_TIMEOUT = 30  # seconds
BCRYPT_ROUNDS = 12
DATABASE_PATH = "auth_system.db"
FINGERPRINT_DEVICE_INDEX = 0
MIN_PASSWORD_LENGTH = 8
SESSION_TIMEOUT_MINUTES = 30
```

## 10. Testing Strategy

### 10.1 Unit Tests
- Password hashing/verification
- Database operations
- Lockout logic
- Fingerprint template matching (mocked)

### 10.2 Integration Tests
- Full login flow
- Registration flow
- Lockout and unlock behavior
- Fingerprint device operations (requires hardware)

### 10.3 Security Tests
- Brute force protection
- SQL injection prevention
- Password strength validation
- Error message information leakage

## 11. Deployment Requirements

### 11.1 Dependencies
- Python 3.8+
- bcrypt
- sqlite3 (built-in)
- ZKFinger SDK library (libzkfp.so)
- PIL (for image handling during enrollment)
- numpy (for image processing)

### 11.2 Hardware Requirements
- ZKFinger fingerprint scanner device
- USB port for device connection
- Linux operating system (Ubuntu 20.04+ recommended)

### 11.3 Permissions
- Root or sudo access for fingerprint device (udev rules)
- Read/write permissions for database file directory

## 12. Future Enhancements

- Web-based interface (Flask/FastAPI)
- Multi-device support
- Audit log export
- Password reset via admin
- Fingerprint quality metrics
- Backup authentication methods
- LDAP/Active Directory integration

## 13. Approval

This design has been reviewed and approved for implementation.

**Approved by:** User  
**Date:** 2025-03-22  
**Version:** 1.0
