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

## GUI Application

The system includes a modern PyQt5-based GUI in addition to the CLI.

### Running the GUI

```bash
./launch_gui.sh
```

Or directly:

```bash
python3 -m fingerprint_login.gui.run_gui
```

### GUI Features

- **Login Screen**: Username/password with two-factor fingerprint authentication
- **Registration**: User registration with password strength indicator
- **Profile View**: Display user info, fingerprint status, account details
- **Fingerprint Enrollment**: Visual enrollment with progress feedback
- **Activity Logs**: View and export login attempt history
- **Admin Panel**: User management (unlock, enable/disable, reset fingerprints)

### GUI Architecture

```
fingerprint_login/gui/
├── run_gui.py          # Entry point
├── styles.py           # QSS styling
├── worker_thread.py    # Async fingerprint operations
├── login_dialog.py     # Login screen
├── register_dialog.py  # Registration
├── main_window.py      # Main window with sidebar
├── profile_widget.py   # User profile
├── fingerprint_dialog.py  # Enrollment
├── logs_widget.py      # Activity logs
└── admin_panel.py      # Admin management
```

### Switching Between CLI and GUI

- CLI: `python3 run.py` or `./launch.sh`
- GUI: `python3 -m fingerprint_login.gui.run_gui` or `./launch_gui.sh`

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
