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

1. Clone or download the repository:
```bash
cd /home/schuyler/code
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Ensure fingerprint device is connected and udev rules are configured

4. Run the application:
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
├── __init__.py          # Package initialization
├── config.py            # Configuration constants
├── exceptions.py        # Custom exceptions
├── models.py            # Data models (User)
├── database.py          # Database operations
├── auth.py              # Authentication logic
├── fingerprint.py       # SDK wrapper
└── main.py              # CLI interface

tests/
├── __init__.py
├── test_exceptions.py   # Exception tests
├── test_models.py       # User model tests
├── test_database.py     # Database tests
├── test_auth.py         # Authentication tests
├── test_fingerprint.py  # Fingerprint SDK tests
└── test_integration.py  # Integration tests

run.py                   # Application entry point
requirements.txt         # Python dependencies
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

Run with coverage:
```bash
python -m pytest tests/ -v --cov=fingerprint_login
```

## Security Features

- Bcrypt password hashing with unique salt
- Fingerprint templates stored as irreversible binary data
- Account lockout prevents brute force attacks
- Generic error messages prevent information leakage
- All authentication attempts logged

## Configuration

Edit `fingerprint_login/config.py` to customize:

| Setting | Default | Description |
|---------|---------|-------------|
| `MAX_LOGIN_ATTEMPTS` | 5 | Failed attempts before lockout |
| `LOCKOUT_DURATION_MINUTES` | 30 | Lockout duration in minutes |
| `MIN_PASSWORD_LENGTH` | 8 | Minimum password length |
| `DATABASE_PATH` | `auth_system.db` | Database file location |
| `BCRYPT_ROUNDS` | 12 | Password hashing strength |
| `FINGERPRINT_CAPTURE_TIMEOUT` | 30 | Fingerprint scan timeout (seconds) |

Environment variables:
- `AUTH_DB_PATH` - Override database path
- `ZKFP_SDK_PATH` - Override SDK library path

## License

This project is for educational and development purposes.
