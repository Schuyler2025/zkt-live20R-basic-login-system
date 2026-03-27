# Fingerprint Login System

[English](./README.md) | [中文](./README.zh-CN.md)

A Python authentication system that combines password verification with fingerprint-based second-factor authentication using the ZKTeco ZKFinger SDK.

This repository includes:

- a CLI application for registration, login, and admin operations
- a PyQt5 GUI for login, registration, fingerprint enrollment, logs, and profile management
- SQLite-backed storage for users and audit history

## Features

- Password + fingerprint two-factor authentication
- User registration with password validation
- Account lockout after repeated failed logins
- Fingerprint enrollment and verification
- Admin operations for user management
- Audit logging of authentication activity
- CLI and desktop GUI interfaces

## Tech Stack

- Python 3.12
- SQLite
- PyQt5
- bcrypt
- ZKTeco ZKFinger SDK

## Requirements

- Linux machine
- Python 3.12 or compatible Python 3.x environment
- A supported ZKFinger-compatible fingerprint device
- The vendor ZKFinger SDK libraries installed locally
- Sufficient device access permissions for the fingerprint scanner

## Important Note About the SDK

The ZKFinger SDK is a third-party vendor dependency and is not included in this public repository.

Before running the application, you need to obtain the SDK from the hardware vendor and place its Linux libraries on your machine. The application expects the SDK shared libraries to be available through `LD_LIBRARY_PATH`, or through your own local configuration.

The example launcher scripts in this repository assume a local SDK path and may need to be edited for your system.

## Installation

1. Clone the repository:

```bash
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
```

2. Create a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install Python dependencies:

```bash
pip install -r requirements.txt
```

4. Configure the ZKFinger SDK library path.

Example:

```bash
export LD_LIBRARY_PATH=/path/to/ZKFingerSDK/libs:$LD_LIBRARY_PATH
```

5. Connect the fingerprint device and ensure any required udev rules or device permissions are configured on your system.

## Running the Application

### CLI

Run the CLI directly:

```bash
python run.py
```

Or:

```bash
python -m fingerprint_login.main
```

### GUI

Run the GUI directly:

```bash
python -m fingerprint_login.gui.run_gui
```

### Launcher Scripts

This repository also includes:

- `launch.sh`
- `launch_gui.sh`

These scripts are convenience wrappers for a local development machine. Review and adjust the SDK path inside them before using them on another system.

## First-Time Usage

1. Start the CLI or GUI
2. Register a user account
3. Enroll a fingerprint when prompted
4. Log in with your username, password, and fingerprint

## Project Structure

```text
fingerprint_login/
├── __init__.py
├── auth.py
├── config.py
├── database.py
├── exceptions.py
├── fingerprint.py
├── main.py
├── models.py
└── gui/
    ├── admin_panel.py
    ├── fingerprint_dialog.py
    ├── login_dialog.py
    ├── logs_widget.py
    ├── main_window.py
    ├── profile_widget.py
    ├── register_dialog.py
    ├── run_gui.py
    ├── styles.py
    └── worker_thread.py

tests/
├── test_auth.py
├── test_database.py
├── test_exceptions.py
├── test_fingerprint.py
├── test_integration.py
└── test_models.py
```

## Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

Run the GUI regression test added for recent UI fixes:

```bash
python -m unittest fingerprint_login.tests.test_register_dialog
```

## Configuration

Key settings live in `fingerprint_login/config.py`.

Notable options include:

- maximum login attempts
- lockout duration
- minimum password length
- database path
- bcrypt cost
- fingerprint capture timeout

Environment variables:

- `AUTH_DB_PATH`: override the SQLite database path
- `ZKFP_SDK_PATH`: override the SDK library location if your runtime code supports it

## Security Notes

- Passwords are hashed with bcrypt
- Fingerprint data is stored as templates, not raw images
- Generic authentication errors reduce information leakage
- Account lockout reduces brute-force risk
- Authentication activity is logged for audit purposes

## Limitations

- Hardware-dependent: requires a compatible fingerprint scanner
- Linux-focused setup
- Third-party SDK installation is manual
- Device permissions and SDK paths vary by machine

## License

This project is provided for educational and development purposes. Review the ZKFinger SDK license separately before redistributing or packaging vendor components.
