# Fingerprint Login System GUI Design Document

**Date:** 2025-03-23  
**Status:** Approved  
**Framework:** PyQt5/PySide6  
**Scope:** Enhanced GUI with login, registration, profile, admin panel, and activity logs

## 1. Overview

This document describes a desktop GUI application built with PyQt5/PySide6 that wraps the existing fingerprint login system. The GUI provides a modern, user-friendly interface without modifying any existing backend code.

### 1.1 Requirements
- Python 3.8+
- PyQt5 or PySide6
- All existing backend modules (fingerprint_login package)
- No modifications to existing code

### 1.2 Scope
- Login window with two-factor authentication
- User registration with password strength indicator
- Main application window with sidebar navigation
- User profile view
- Fingerprint enrollment with visual feedback
- Activity logs viewer
- Admin panel for user management

## 2. Architecture

### 2.1 Project Structure

```
fingerprint_login/
├── __init__.py                    # Package marker
├── config.py                      # Configuration constants
├── exceptions.py                  # Custom exceptions
├── models.py                      # Data models (User)
├── database.py                    # Database operations
├── auth.py                        # Authentication manager
├── fingerprint.py                 # Fingerprint SDK wrapper
├── main.py                        # CLI interface (unchanged)
└── gui/                           # NEW: GUI package
    ├── __init__.py
    ├── main_window.py             # Main application window
    ├── login_dialog.py            # Login screen
    ├── register_dialog.py         # Registration dialog
    ├── admin_panel.py             # Admin management panel
    ├── profile_widget.py          # User profile view
    ├── fingerprint_dialog.py      # Fingerprint enrollment
    ├── logs_widget.py             # Activity logs viewer
    ├── styles.py                  # UI styling and theming
    └── run_gui.py                 # GUI entry point
```

### 2.2 Design Principles

**Wrapper Architecture:**
- GUI is a pure wrapper around existing backend
- Uses AuthManager, Database, FingerprintDevice from existing modules
- No modifications to any existing code
- Imports existing modules via `from fingerprint_login import ...`

**Separation of Concerns:**
- Each screen is a separate widget/dialog
- Shared styling in `styles.py`
- Signal/slot pattern for async operations
- Worker threads for blocking operations (fingerprint scanning)

## 3. GUI Components

### 3.1 Login Dialog (login_dialog.py)

**Layout:**
- Centered dialog with fixed size (400x300)
- Application logo/icon at top
- Username input field
- Password input field (masked)
- "Login" button (primary action)
- "Register" link (secondary)
- Status label for messages

**Features:**
- Password field with show/hide toggle
- Input validation (non-empty fields)
- Two-factor flow: password → fingerprint prompt
- Error messages with red styling
- Loading indicator during authentication

**Integration:**
```python
auth_manager = AuthManager(Database())
fp_device = FingerprintDevice()

# Password auth first
try:
    user = auth_manager.authenticate(username, password)
    if user.fingerprint_template:
        # Show fingerprint dialog
        if fp_device.verify(user.fingerprint_template):
            emit login_successful(user)
except AuthenticationError as e:
    show_error(str(e))
```

### 3.2 Registration Dialog (register_dialog.py)

**Layout:**
- Centered dialog (450x400)
- Username input
- Password input with strength meter
- Confirm password input
- "Register" button
- "Back to Login" link

**Features:**
- Real-time password strength indicator (weak/medium/strong)
- Password requirements checklist
- Username availability check (optional)
- Success message with option to enroll fingerprint
- Automatic login after successful registration

**Integration:**
```python
if password == confirm_password:
    user = auth_manager.register_user(username, password)
    # Ask to enroll fingerprint
    if enroll_now:
        open_fingerprint_dialog(user)
```

### 3.3 Main Window (main_window.py)

**Layout:**
- Main window (1000x700)
- Left sidebar (200px width)
  - User info header (avatar, username)
  - Navigation buttons:
    - Profile
    - Enroll Fingerprint
    - Activity Logs
    - Admin Panel (admin only)
    - Logout
- Right content area (stacked widgets)

**Features:**
- Persistent sidebar across all views
- Highlight active section
- Logout confirmation
- Session timeout warning (optional)

### 3.4 Profile Widget (profile_widget.py)

**Layout:**
- Card-based layout
- Profile picture placeholder
- User details grid:
  - Username
  - Account Status (Active/Disabled badge)
  - Fingerprint Status (Enrolled/Not Enrolled)
  - Created Date
  - Last Login

**Features:**
- Edit profile button (optional)
- Fingerprint enrollment button (if not enrolled)
- Status badges with color coding

**Integration:**
```python
user = database.get_user_by_username(current_user.username)
display_user_info(user)
```

### 3.5 Fingerprint Enrollment Dialog (fingerprint_dialog.py)

**Layout:**
- Modal dialog (500x400)
- Large fingerprint icon/illustration
- Progress bar (0-100%)
- Status text: "Place your finger on the scanner"
- Step indicator: "Scan 1/3", "Scan 2/3", "Scan 3/3"
- Cancel button

**Features:**
- Visual progress through 3 scans
- Success checkmark animation
- Error handling with retry option
- Instructions: "Remove finger, then place again..."
- Worker thread for scanning (non-blocking)

**Integration:**
```python
# Worker thread
fp_device.open_device()
fp_device.init_database()
template = fp_device.enroll()
database.update_user_fingerprint(user_id, template)
```

### 3.6 Activity Logs Widget (logs_widget.py)

**Layout:**
- Table view with columns:
  - Timestamp
  - Success/Failure (icon)
  - Reason
  - IP Address
- Filter controls:
  - Date range picker
  - Success/Failure filter
  - Search box
- Export button (CSV)

**Features:**
- Sortable columns
- Pagination or scrollable
- Refresh button
- Color-coded rows (green=success, red=failure)

**Integration:**
```python
attempts = database.get_recent_login_attempts(user_id, limit=100)
populate_table(attempts)
```

### 3.7 Admin Panel (admin_panel.py)

**Layout:**
- Table view with user list
- Columns: ID, Username, Status, Fingerprint, Actions
- Toolbar with:
  - Search box
  - Refresh button
  - Filter dropdown (All/Active/Disabled/Locked)

**Actions (per user):**
- Unlock button (if locked)
- Disable/Enable button
- Reset Fingerprint button
- View Details button

**Features:**
- Bulk actions (optional)
- Confirmation dialogs for destructive actions
- Real-time status updates

**Integration:**
```python
users = database.get_all_users()
for user in users:
    is_locked = database.is_user_locked(user.id)
    add_row_to_table(user, is_locked)
```

### 3.8 Styles (styles.py)

**Color Palette:**
```python
PRIMARY_COLOR = "#2196F3"      # Blue
SUCCESS_COLOR = "#4CAF50"      # Green
ERROR_COLOR = "#f44336"        # Red
WARNING_COLOR = "#ff9800"      # Orange
BACKGROUND_COLOR = "#f5f5f5"   # Light gray
CARD_COLOR = "#ffffff"         # White
TEXT_COLOR = "#333333"         # Dark gray
```

**Shared Styles:**
- Button styles (primary, secondary, danger)
- Input field styles (default, error, success)
- Card/container styles
- Typography (font sizes, weights)
- Spacing constants

## 4. Data Flow & Integration

### 4.1 Backend Integration Pattern

All GUI components use existing backend modules:

```python
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import AuthenticationError

class GUIComponent:
    def __init__(self):
        self.db = Database()
        self.auth = AuthManager(self.db)
        self.fp_device = FingerprintDevice()
```

### 4.2 Threading Strategy

**Problem:** Fingerprint scanning blocks while waiting for finger

**Solution:** Worker threads with signals

```python
from PyQt5.QtCore import QThread, pyqtSignal

class FingerprintWorker(QThread):
    scan_complete = pyqtSignal(bytes)
    scan_error = pyqtSignal(str)
    
    def __init__(self, fp_device):
        super().__init__()
        self.fp_device = fp_device
        
    def run(self):
        try:
            template = self.fp_device.enroll()
            self.scan_complete.emit(template)
        except Exception as e:
            self.scan_error.emit(str(e))
```

### 4.3 Error Handling

**Strategy:**
- Catch all backend exceptions in GUI layer
- Convert to user-friendly messages
- Never expose internal error details
- Use visual feedback (red borders, icons)

**Example:**
```python
try:
    user = self.auth.authenticate(username, password)
except AccountLockedError as e:
    self.show_error(f"Account locked. Try again after {e.unlock_time}")
except InvalidCredentialsError:
    self.show_error("Invalid username or password")
except Exception:
    self.show_error("An error occurred. Please try again.")
```

### 4.4 State Management

**Current User:**
- Stored in MainWindow
- Passed to child widgets as needed
- Cleared on logout

**Session:**
- No explicit session management (stateless)
- Database stores all persistent state
- Current user determines available actions

## 5. File Structure Details

### 5.1 gui/__init__.py
```python
"""GUI package for fingerprint login system."""

__version__ = "1.0.0"
```

### 5.2 gui/run_gui.py
```python
#!/usr/bin/env python3
"""Entry point for GUI application."""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import QApplication
from fingerprint_login.gui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    
    # Set application-wide stylesheet
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    # Show login dialog first
    from fingerprint_login.gui.login_dialog import LoginDialog
    login = LoginDialog()
    
    if login.exec_() == LoginDialog.Accepted:
        user = login.get_authenticated_user()
        window = MainWindow(user)
        window.show()
        sys.exit(app.exec_())

if __name__ == "__main__":
    main()
```

### 5.3 gui/styles.py
Key functions:
- `get_application_stylesheet()` - Global QSS stylesheet
- `get_button_styles()` - Button style definitions
- `get_input_styles()` - Input field styles
- Color constants
- Font constants

## 6. Testing Strategy

### 6.1 Manual Testing
- Login with valid/invalid credentials
- Registration flow
- Fingerprint enrollment (requires hardware)
- Admin operations
- Error scenarios (lockout, disabled account)

### 6.2 Automated Testing (Optional)
- Mock FingerprintDevice for tests
- Test GUI components in isolation
- Integration tests with backend

## 7. Dependencies

### 7.1 Required
```
PyQt5>=5.15.0
# OR
PySide6>=6.0.0
```

### 7.2 Existing (from backend)
```
bcrypt>=4.0.0
Pillow>=9.0.0
numpy>=1.21.0
```

## 8. Future Enhancements

- Theme switching (dark/light mode)
- User profile pictures
- Dashboard with statistics
- Auto-logout on inactivity
- Multi-language support
- Fingerprint image preview during enrollment

## 9. Approval

This design has been reviewed and approved for implementation.

**Approved by:** User  
**Date:** 2025-03-23  
**Version:** 1.0
