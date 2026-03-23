# Fingerprint Login System GUI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a PyQt5/PySide6 desktop GUI that wraps the existing fingerprint login system without modifying backend code.

**Architecture:** Wrapper pattern where GUI components import and use existing backend modules (AuthManager, Database, FingerprintDevice). Each screen is a separate widget/dialog. Uses signal/slot pattern for async operations with worker threads for fingerprint scanning.

**Tech Stack:** Python 3.8+, PyQt5 (or PySide6), existing fingerprint_login backend modules

---

## File Structure

```
fingerprint_login/
├── __init__.py                    # Package marker (existing)
├── config.py                      # Configuration (existing)
├── exceptions.py                  # Exceptions (existing)
├── models.py                      # Models (existing)
├── database.py                    # Database (existing)
├── auth.py                        # Auth (existing)
├── fingerprint.py                 # Fingerprint SDK (existing)
├── main.py                        # CLI (existing)
└── gui/                           # NEW FOLDER
    ├── __init__.py                # Package marker
    ├── styles.py                  # UI styling constants and QSS
    ├── worker_thread.py           # Worker thread for fingerprint scanning
    ├── login_dialog.py            # Login screen
    ├── register_dialog.py         # Registration dialog
    ├── main_window.py             # Main application window with sidebar
    ├── profile_widget.py          # User profile view
    ├── fingerprint_dialog.py      # Fingerprint enrollment dialog
    ├── logs_widget.py             # Activity logs table
    ├── admin_panel.py             # Admin user management
    └── run_gui.py                 # GUI entry point
```

---

## Phase 1: Foundation

### Task 1: Create GUI Package Structure

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/__init__.py`
- Modify: `/home/schuyler/code/requirements.txt`

- [ ] **Step 1: Create GUI package directory and init file**

```bash
mkdir -p /home/schuyler/code/fingerprint_login/gui
touch /home/schuyler/code/fingerprint_login/gui/__init__.py
```

Create `/home/schuyler/code/fingerprint_login/gui/__init__.py`:

```python
"""GUI package for fingerprint login system."""

__version__ = "1.0.0"
```

- [ ] **Step 2: Update requirements.txt with PyQt5**

Modify `/home/schuyler/code/requirements.txt` - add to end:

```
PyQt5>=5.15.0
# OR use PySide6>=6.0.0 if preferred
```

- [ ] **Step 3: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/ requirements.txt
git commit -m "feat: add GUI package structure and PyQt5 dependency"
```

---

### Task 2: Create Styles Module

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/styles.py`

- [ ] **Step 1: Create styles module with constants and QSS**

Create `/home/schuyler/code/fingerprint_login/gui/styles.py`:

```python
"""UI styling and theming for fingerprint login GUI."""

# Color Palette
PRIMARY_COLOR = "#2196F3"          # Blue
PRIMARY_DARK = "#1976D2"           # Dark blue
SUCCESS_COLOR = "#4CAF50"          # Green
ERROR_COLOR = "#f44336"            # Red
WARNING_COLOR = "#ff9800"          # Orange
BACKGROUND_COLOR = "#f5f5f5"       # Light gray
CARD_COLOR = "#ffffff"             # White
TEXT_COLOR = "#333333"             # Dark gray
TEXT_SECONDARY = "#666666"         # Medium gray
BORDER_COLOR = "#e0e0e0"           # Border gray

def get_application_stylesheet() -> str:
    """Return the global QSS stylesheet for the application."""
    return """
    QMainWindow {
        background-color: #f5f5f5;
    }
    
    QDialog {
        background-color: #ffffff;
    }
    
    QWidget {
        font-family: 'Segoe UI', Arial, sans-serif;
        font-size: 13px;
    }
    
    /* Buttons */
    QPushButton {
        background-color: #2196F3;
        color: white;
        border: none;
        border-radius: 4px;
        padding: 10px 20px;
        font-weight: bold;
        min-width: 100px;
    }
    
    QPushButton:hover {
        background-color: #1976D2;
    }
    
    QPushButton:pressed {
        background-color: #1565C0;
    }
    
    QPushButton:disabled {
        background-color: #BDBDBD;
        color: #757575;
    }
    
    QPushButton#secondary {
        background-color: transparent;
        color: #2196F3;
        border: 1px solid #2196F3;
    }
    
    QPushButton#secondary:hover {
        background-color: #E3F2FD;
    }
    
    QPushButton#danger {
        background-color: #f44336;
    }
    
    QPushButton#danger:hover {
        background-color: #d32f2f;
    }
    
    /* Input Fields */
    QLineEdit {
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        padding: 10px;
        background-color: white;
    }
    
    QLineEdit:focus {
        border: 2px solid #2196F3;
    }
    
    QLineEdit:error {
        border: 2px solid #f44336;
    }
    
    /* Labels */
    QLabel {
        color: #333333;
    }
    
    QLabel#title {
        font-size: 24px;
        font-weight: bold;
        color: #333333;
    }
    
    QLabel#subtitle {
        font-size: 16px;
        color: #666666;
    }
    
    QLabel#error {
        color: #f44336;
        font-size: 12px;
    }
    
    QLabel#success {
        color: #4CAF50;
    }
    
    /* Sidebar */
    QFrame#sidebar {
        background-color: #263238;
        min-width: 200px;
        max-width: 200px;
    }
    
    QPushButton#sidebar_button {
        background-color: transparent;
        color: #B0BEC5;
        border: none;
        text-align: left;
        padding: 15px 20px;
        font-weight: normal;
    }
    
    QPushButton#sidebar_button:hover {
        background-color: #37474F;
        color: white;
    }
    
    QPushButton#sidebar_button:checked {
        background-color: #2196F3;
        color: white;
    }
    
    /* Tables */
    QTableWidget {
        background-color: white;
        border: 1px solid #e0e0e0;
        gridline-color: #e0e0e0;
    }
    
    QTableWidget::item {
        padding: 10px;
    }
    
    QHeaderView::section {
        background-color: #f5f5f5;
        padding: 10px;
        border: none;
        border-bottom: 2px solid #e0e0e0;
        font-weight: bold;
    }
    
    /* Progress Bar */
    QProgressBar {
        border: 1px solid #e0e0e0;
        border-radius: 4px;
        text-align: center;
    }
    
    QProgressBar::chunk {
        background-color: #2196F3;
        border-radius: 4px;
    }
    
    /* Cards */
    QFrame#card {
        background-color: white;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
    }
    """


def get_password_strength_style(strength: str) -> str:
    """Return style for password strength indicator."""
    styles = {
        "weak": "color: #f44336; font-weight: bold;",
        "medium": "color: #ff9800; font-weight: bold;",
        "strong": "color: #4CAF50; font-weight: bold;"
    }
    return styles.get(strength, "")
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/styles.py
git commit -m "feat: add GUI styles module with QSS stylesheet"
```

---

### Task 3: Create Worker Thread for Fingerprint Operations

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/worker_thread.py`

- [ ] **Step 1: Create worker thread for async fingerprint operations**

Create `/home/schuyler/code/fingerprint_login/gui/worker_thread.py`:

```python
"""Worker threads for async fingerprint operations."""
from PyQt5.QtCore import QThread, pyqtSignal
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import DeviceError


class FingerprintEnrollmentWorker(QThread):
    """Worker thread for fingerprint enrollment to prevent UI blocking."""
    
    # Signals
    scan_progress = pyqtSignal(int, str)  # scan_number, message
    enrollment_complete = pyqtSignal(bytes)  # template
    enrollment_error = pyqtSignal(str)  # error_message
    
    def __init__(self, fp_device: FingerprintDevice, parent=None):
        """Initialize worker with fingerprint device.
        
        Args:
            fp_device: Initialized FingerprintDevice
            parent: Parent QObject
        """
        super().__init__(parent)
        self.fp_device = fp_device
        self._is_running = True
    
    def run(self):
        """Run enrollment process."""
        try:
            # Enrollment captures 3 scans internally
            template = self.fp_device.enroll()
            self.enrollment_complete.emit(template)
        except DeviceError as e:
            self.enrollment_error.emit(str(e))
        except Exception as e:
            self.enrollment_error.emit(f"Unexpected error: {str(e)}")
    
    def stop(self):
        """Request thread to stop (for cancellation)."""
        self._is_running = False
        self.wait(1000)  # Wait up to 1 second for graceful shutdown


class FingerprintVerifyWorker(QThread):
    """Worker thread for fingerprint verification."""
    
    # Signals
    verify_complete = pyqtSignal(bool)  # success
    verify_error = pyqtSignal(str)  # error_message
    
    def __init__(self, fp_device: FingerprintDevice, 
                 stored_template: bytes, parent=None):
        """Initialize worker.
        
        Args:
            fp_device: Initialized FingerprintDevice
            stored_template: Template to verify against
            parent: Parent QObject
        """
        super().__init__(parent)
        self.fp_device = fp_device
        self.stored_template = stored_template
    
    def run(self):
        """Run verification process."""
        try:
            match = self.fp_device.verify(self.stored_template)
            self.verify_complete.emit(match)
        except DeviceError as e:
            self.verify_error.emit(str(e))
        except Exception as e:
            self.verify_error.emit(f"Unexpected error: {str(e)}")
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/worker_thread.py
git commit -m "feat: add worker threads for async fingerprint operations"
```

---

## Phase 2: Login and Registration

### Task 4: Create Login Dialog

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/login_dialog.py`

- [ ] **Step 1: Create login dialog with username/password fields**

Create `/home/schuyler/code/fingerprint_login/gui/login_dialog.py`:

```python
"""Login dialog for fingerprint login system."""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox, QApplication
)
from PyQt5.QtCore import Qt, pyqtSignal
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import (
    AuthenticationError, AccountLockedError,
    UserNotFoundError, InactiveUserError
)
from fingerprint_login.gui.worker_thread import FingerprintVerifyWorker


class LoginDialog(QDialog):
    """Login dialog with two-factor authentication."""
    
    # Signal emitted when login is successful
    login_successful = pyqtSignal(object)  # User object
    
    def __init__(self, parent=None):
        """Initialize login dialog."""
        super().__init__(parent)
        
        # Initialize backend
        self.db = Database()
        self.auth = AuthManager(self.db)
        self.fp_device = None
        self.current_user = None
        self.verify_worker = None
        
        self.init_ui()
        self.setWindowTitle("Fingerprint Login System")
        self.setFixedSize(400, 350)
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 40, 40, 40)
        
        # Title
        title = QLabel("Login")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Enter your credentials")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Username
        username_label = QLabel("Username:")
        layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter username")
        layout.addWidget(self.username_input)
        
        # Password
        password_label = QLabel("Password:")
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter password")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)
        
        # Error label
        self.error_label = QLabel("")
        self.error_label.setObjectName("error")
        self.error_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error_label)
        
        layout.addSpacing(10)
        
        # Login button
        self.login_button = QPushButton("Login")
        self.login_button.clicked.connect(self.on_login)
        layout.addWidget(self.login_button)
        
        # Register link
        register_layout = QHBoxLayout()
        register_layout.addStretch()
        register_label = QLabel("Don't have an account?")
        register_layout.addWidget(register_label)
        
        self.register_button = QPushButton("Register")
        self.register_button.setObjectName("secondary")
        self.register_button.setFlat(True)
        self.register_button.clicked.connect(self.on_register)
        register_layout.addWidget(self.register_button)
        register_layout.addStretch()
        
        layout.addLayout(register_layout)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def on_login(self):
        """Handle login button click."""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            self.error_label.setText("Please enter both username and password")
            return
        
        self.error_label.setText("")
        self.login_button.setEnabled(False)
        self.login_button.setText("Authenticating...")
        
        try:
            # Step 1: Password authentication
            user = self.auth.authenticate(username, password)
            self.current_user = user
            
            # Step 2: Fingerprint verification (if enrolled)
            if user.fingerprint_template:
                self.show_fingerprint_dialog()
            else:
                # No fingerprint - login successful
                self.login_successful.emit(user)
                self.accept()
                
        except AccountLockedError as e:
            self.error_label.setText(f"Account locked. Try again later.")
        except (UserNotFoundError, InactiveUserError, AuthenticationError):
            self.error_label.setText("Invalid username or password")
        except Exception as e:
            self.error_label.setText("An error occurred. Please try again.")
        finally:
            self.login_button.setEnabled(True)
            self.login_button.setText("Login")
    
    def show_fingerprint_dialog(self):
        """Show fingerprint verification dialog."""
        reply = QMessageBox.question(
            self, "Fingerprint Verification",
            "Password accepted. Please scan your fingerprint to continue.",
            QMessageBox.Ok | QMessageBox.Cancel
        )
        
        if reply == QMessageBox.Ok:
            self.verify_fingerprint()
        else:
            self.login_button.setEnabled(True)
            self.login_button.setText("Login")
    
    def verify_fingerprint(self):
        """Verify fingerprint using worker thread."""
        try:
            # Initialize fingerprint device
            self.fp_device = FingerprintDevice()
            self.fp_device.init()
            self.fp_device.open_device()
            self.fp_device.init_database()
            
            # Show scanning message
            self.error_label.setObjectName("success")
            self.error_label.setStyleSheet("color: #4CAF50;")
            self.error_label.setText("Place your finger on the scanner...")
            
            # Start verification worker
            self.verify_worker = FingerprintVerifyWorker(
                self.fp_device, self.current_user.fingerprint_template
            )
            self.verify_worker.verify_complete.connect(self.on_verify_complete)
            self.verify_worker.verify_error.connect(self.on_verify_error)
            self.verify_worker.start()
            
        except Exception as e:
            self.error_label.setObjectName("error")
            self.error_label.setStyleSheet("color: #f44336;")
            self.error_label.setText(f"Fingerprint device error: {str(e)}")
            self.login_button.setEnabled(True)
            self.login_button.setText("Login")
    
    def on_verify_complete(self, match: bool):
        """Handle fingerprint verification result."""
        if match:
            self.error_label.setText("Fingerprint verified!")
            self.login_successful.emit(self.current_user)
            self.accept()
        else:
            self.error_label.setObjectName("error")
            self.error_label.setStyleSheet("color: #f44336;")
            self.error_label.setText("Fingerprint does not match")
            self.login_button.setEnabled(True)
            self.login_button.setText("Login")
        
        # Cleanup
        if self.fp_device:
            self.fp_device.cleanup()
            self.fp_device = None
    
    def on_verify_error(self, error: str):
        """Handle fingerprint verification error."""
        self.error_label.setObjectName("error")
        self.error_label.setStyleSheet("color: #f44336;")
        self.error_label.setText(f"Fingerprint error: {error}")
        self.login_button.setEnabled(True)
        self.login_button.setText("Login")
        
        # Cleanup
        if self.fp_device:
            self.fp_device.cleanup()
            self.fp_device = None
    
    def on_register(self):
        """Open registration dialog."""
        from fingerprint_login.gui.register_dialog import RegisterDialog
        
        register_dialog = RegisterDialog(self)
        if register_dialog.exec_() == RegisterDialog.Accepted:
            user = register_dialog.get_registered_user()
            self.login_successful.emit(user)
            self.accept()
    
    def get_authenticated_user(self):
        """Return authenticated user after successful login."""
        return self.current_user
    
    def closeEvent(self, event):
        """Handle dialog close - cleanup resources."""
        if self.verify_worker and self.verify_worker.isRunning():
            self.verify_worker.stop()
        if self.fp_device:
            self.fp_device.cleanup()
        event.accept()


if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    dialog = LoginDialog()
    if dialog.exec_() == QDialog.Accepted:
        user = dialog.get_authenticated_user()
        print(f"Login successful: {user.username}")
    sys.exit(0)
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/login_dialog.py
git commit -m "feat: add login dialog with two-factor authentication"
```

---

### Task 5: Create Registration Dialog

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/register_dialog.py`

- [ ] **Step 1: Create registration dialog with password strength indicator**

Create `/home/schuyler/code/fingerprint_login/gui/register_dialog.py`:

```python
"""Registration dialog for fingerprint login system."""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QMessageBox
)
from PyQt5.QtCore import Qt
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.exceptions import AuthenticationError


class RegisterDialog(QDialog):
    """Registration dialog for new users."""
    
    def __init__(self, parent=None):
        """Initialize registration dialog."""
        super().__init__(parent)
        
        # Initialize backend
        self.db = Database()
        self.auth = AuthManager(self.db)
        self.registered_user = None
        
        self.init_ui()
        self.setWindowTitle("Register - Fingerprint Login System")
        self.setFixedSize(450, 450)
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 30, 40, 30)
        
        # Title
        title = QLabel("Create Account")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Subtitle
        subtitle = QLabel("Fill in your details to register")
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)
        
        layout.addSpacing(20)
        
        # Username
        username_label = QLabel("Username:")
        layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Choose a username")
        layout.addWidget(self.username_input)
        
        # Password
        password_label = QLabel("Password:")
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Create a password (min 8 characters)")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.textChanged.connect(self.check_password_strength)
        layout.addWidget(self.password_input)
        
        # Password strength indicator
        strength_layout = QHBoxLayout()
        self.strength_label = QLabel("Password strength: ")
        self.strength_value = QLabel("Enter password")
        self.strength_value.setStyleSheet("color: #666666;")
        strength_layout.addWidget(self.strength_label)
        strength_layout.addWidget(self.strength_value)
        strength_layout.addStretch()
        layout.addLayout(strength_layout)
        
        # Confirm password
        confirm_label = QLabel("Confirm Password:")
        layout.addWidget(confirm_label)
        
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("Confirm your password")
        self.confirm_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.confirm_input)
        
        # Error label
        self.error_label = QLabel("")
        self.error_label.setObjectName("error")
        self.error_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error_label)
        
        layout.addSpacing(10)
        
        # Register button
        self.register_button = QPushButton("Register")
        self.register_button.clicked.connect(self.on_register)
        layout.addWidget(self.register_button)
        
        # Back to login link
        back_layout = QHBoxLayout()
        back_layout.addStretch()
        back_label = QLabel("Already have an account?")
        back_layout.addWidget(back_label)
        
        self.back_button = QPushButton("Back to Login")
        self.back_button.setObjectName("secondary")
        self.back_button.setFlat(True)
        self.back_button.clicked.connect(self.reject)
        back_layout.addWidget(self.back_button)
        back_layout.addStretch()
        
        layout.addLayout(back_layout)
        layout.addStretch()
        
        self.setLayout(layout)
    
    def check_password_strength(self):
        """Check and display password strength."""
        password = self.password_input.text()
        
        if not password:
            self.strength_value.setText("Enter password")
            self.strength_value.setStyleSheet("color: #666666;")
        elif len(password) < 8:
            self.strength_value.setText("Weak")
            self.strength_value.setStyleSheet("color: #f44336; font-weight: bold;")
        elif len(password) < 12:
            self.strength_value.setText("Medium")
            self.strength_value.setStyleSheet("color: #ff9800; font-weight: bold;")
        else:
            self.strength_value.setText("Strong")
            self.strength_value.setStyleSheet("color: #4CAF50; font-weight: bold;")
    
    def on_register(self):
        """Handle register button click."""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        confirm = self.confirm_input.text()
        
        # Validation
        if not username:
            self.error_label.setText("Please enter a username")
            return
        
        if not password:
            self.error_label.setText("Please enter a password")
            return
        
        if password != confirm:
            self.error_label.setText("Passwords do not match")
            return
        
        if len(password) < 8:
            self.error_label.setText("Password must be at least 8 characters")
            return
        
        self.error_label.setText("")
        self.register_button.setEnabled(False)
        self.register_button.setText("Registering...")
        
        try:
            # Register user
            user = self.auth.register_user(username, password)
            self.registered_user = user
            
            # Ask about fingerprint enrollment
            reply = QMessageBox.question(
                self, "Registration Successful",
                f"User '{username}' registered successfully!\\n\\n"
                "Would you like to enroll a fingerprint now?",
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                # Open fingerprint enrollment dialog
                from fingerprint_login.gui.fingerprint_dialog import FingerprintEnrollmentDialog
                enroll_dialog = FingerprintEnrollmentDialog(user, self)
                if enroll_dialog.exec_() == QDialog.Accepted:
                    # Refresh user data
                    self.registered_user = self.db.get_user_by_username(username)
            
            self.accept()
            
        except AuthenticationError as e:
            self.error_label.setText(str(e))
        except Exception as e:
            if "already exists" in str(e).lower():
                self.error_label.setText("Username already exists")
            else:
                self.error_label.setText("Registration failed. Please try again.")
        finally:
            self.register_button.setEnabled(True)
            self.register_button.setText("Register")
    
    def get_registered_user(self):
        """Return registered user after successful registration."""
        return self.registered_user


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    dialog = RegisterDialog()
    if dialog.exec_() == QDialog.Accepted:
        user = dialog.get_registered_user()
        print(f"Registered: {user.username}")
    sys.exit(0)
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/register_dialog.py
git commit -m "feat: add registration dialog with password strength indicator"
```

---

## Phase 3: Main Window and Navigation

### Task 6: Create Main Window with Sidebar

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/main_window.py`

- [ ] **Step 1: Create main window with sidebar navigation**

Create `/home/schuyler/code/fingerprint_login/gui/main_window.py`:

```python
"""Main application window with sidebar navigation."""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QStackedWidget, QMessageBox
)
from PyQt5.QtCore import Qt, QSize
from fingerprint_login.models import User
from fingerprint_login.gui.profile_widget import ProfileWidget
from fingerprint_login.gui.fingerprint_dialog import FingerprintEnrollmentDialog
from fingerprint_login.gui.logs_widget import LogsWidget
from fingerprint_login.gui.admin_panel import AdminPanel


class MainWindow(QMainWindow):
    """Main application window with sidebar navigation."""
    
    def __init__(self, user: User, parent=None):
        """Initialize main window.
        
        Args:
            user: Authenticated user
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.current_user = user
        self.init_ui()
        self.setWindowTitle("Fingerprint Login System")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)
    
    def init_ui(self):
        """Initialize UI components."""
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main layout
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Content area
        self.content_stack = QStackedWidget()
        self.content_stack.setStyleSheet("background-color: #f5f5f5;")
        
        # Create content widgets
        self.profile_widget = ProfileWidget(self.current_user)
        self.logs_widget = LogsWidget(self.current_user)
        self.admin_panel = None
        
        # Add widgets to stack
        self.content_stack.addWidget(self.profile_widget)
        self.content_stack.addWidget(self.logs_widget)
        
        # Add admin panel only for admin users (simplified: all users see it)
        self.admin_panel = AdminPanel()
        self.content_stack.addWidget(self.admin_panel)
        
        main_layout.addWidget(self.content_stack, 1)
        
        central.setLayout(main_layout)
        
        # Show profile by default
        self.show_profile()
    
    def create_sidebar(self) -> QFrame:
        """Create sidebar with navigation buttons."""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        layout.setContentsMargins(0, 20, 0, 20)
        
        # User info header
        user_frame = QFrame()
        user_layout = QVBoxLayout()
        user_layout.setAlignment(Qt.AlignCenter)
        
        # Avatar placeholder
        avatar = QLabel("👤")
        avatar.setStyleSheet("font-size: 48px;")
        avatar.setAlignment(Qt.AlignCenter)
        user_layout.addWidget(avatar)
        
        # Username
        username_label = QLabel(self.current_user.username)
        username_label.setStyleSheet("color: white; font-weight: bold; font-size: 14px;")
        username_label.setAlignment(Qt.AlignCenter)
        user_layout.addWidget(username_label)
        
        # Status
        status_text = "Active" if self.current_user.is_active else "Disabled"
        status = QLabel(f"Status: {status_text}")
        status.setStyleSheet("color: #B0BEC5; font-size: 11px;")
        status.setAlignment(Qt.AlignCenter)
        user_layout.addWidget(status)
        
        user_frame.setLayout(user_layout)
        layout.addWidget(user_frame)
        
        layout.addSpacing(30)
        
        # Navigation buttons
        self.nav_buttons = []
        
        # Profile button
        self.btn_profile = QPushButton("📋 Profile")
        self.btn_profile.setObjectName("sidebar_button")
        self.btn_profile.setCheckable(True)
        self.btn_profile.clicked.connect(self.show_profile)
        layout.addWidget(self.btn_profile)
        self.nav_buttons.append(self.btn_profile)
        
        # Enroll fingerprint button
        self.btn_enroll = QPushButton("👆 Enroll Fingerprint")
        self.btn_enroll.setObjectName("sidebar_button")
        self.btn_enroll.clicked.connect(self.show_enrollment)
        layout.addWidget(self.btn_enroll)
        self.nav_buttons.append(self.btn_enroll)
        
        # Logs button
        self.btn_logs = QPushButton("📊 Activity Logs")
        self.btn_logs.setObjectName("sidebar_button")
        self.btn_logs.setCheckable(True)
        self.btn_logs.clicked.connect(self.show_logs)
        layout.addWidget(self.btn_logs)
        self.nav_buttons.append(self.btn_logs)
        
        # Admin panel button
        self.btn_admin = QPushButton("⚙️ Admin Panel")
        self.btn_admin.setObjectName("sidebar_button")
        self.btn_admin.setCheckable(True)
        self.btn_admin.clicked.connect(self.show_admin)
        layout.addWidget(self.btn_admin)
        self.nav_buttons.append(self.btn_admin)
        
        layout.addStretch()
        
        # Logout button
        btn_logout = QPushButton("🚪 Logout")
        btn_logout.setObjectName("sidebar_button")
        btn_logout.clicked.connect(self.on_logout)
        layout.addWidget(btn_logout)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def set_active_button(self, active_btn):
        """Set active navigation button."""
        for btn in self.nav_buttons:
            btn.setChecked(btn == active_btn)
    
    def show_profile(self):
        """Show profile widget."""
        self.set_active_button(self.btn_profile)
        self.content_stack.setCurrentWidget(self.profile_widget)
    
    def show_enrollment(self):
        """Show fingerprint enrollment dialog."""
        self.set_active_button(None)  # No active button for modal dialog
        dialog = FingerprintEnrollmentDialog(self.current_user, self)
        if dialog.exec_() == FingerprintEnrollmentDialog.Accepted:
            # Refresh profile to show updated fingerprint status
            self.profile_widget.refresh_user_data()
    
    def show_logs(self):
        """Show activity logs widget."""
        self.set_active_button(self.btn_logs)
        self.logs_widget.refresh_logs()
        self.content_stack.setCurrentWidget(self.logs_widget)
    
    def show_admin(self):
        """Show admin panel."""
        self.set_active_button(self.btn_admin)
        self.admin_panel.refresh_users()
        self.content_stack.setCurrentWidget(self.admin_panel)
    
    def on_logout(self):
        """Handle logout button click."""
        reply = QMessageBox.question(
            self, "Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.close()
    
    def closeEvent(self, event):
        """Handle window close."""
        event.accept()


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from fingerprint_login.database import Database
    
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    # For testing - get first user
    db = Database()
    db.init_database()
    users = db.get_all_users()
    
    if users:
        window = MainWindow(users[0])
        window.show()
        sys.exit(app.exec_())
    else:
        print("No users found")
        sys.exit(1)
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/main_window.py
git commit -m "feat: add main window with sidebar navigation"
```

---

## Phase 4: Content Widgets

### Task 7: Create Profile Widget

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/profile_widget.py`

- [ ] **Step 1: Create profile widget to display user info**

Create `/home/schuyler/code/fingerprint_login/gui/profile_widget.py`:

```python
"""Profile widget to display user information."""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QMessageBox
)
from PyQt5.QtCore import Qt
from fingerprint_login.models import User
from fingerprint_login.database import Database
from fingerprint_login.gui.fingerprint_dialog import FingerprintEnrollmentDialog


class ProfileWidget(QWidget):
    """Widget displaying user profile information."""
    
    def __init__(self, user: User, parent=None):
        """Initialize profile widget.
        
        Args:
            user: User to display
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.current_user = user
        self.db = Database()
        
        self.init_ui()
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("User Profile")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Profile card
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout()
        card_layout.setSpacing(15)
        card_layout.setContentsMargins(30, 30, 30, 30)
        
        # Avatar and username row
        header_layout = QHBoxLayout()
        
        # Avatar
        avatar = QLabel("👤")
        avatar.setStyleSheet("font-size: 64px;")
        header_layout.addWidget(avatar)
        
        header_layout.addSpacing(20)
        
        # User info
        info_layout = QVBoxLayout()
        
        self.username_label = QLabel(f"<b>{self.current_user.username}</b>")
        self.username_label.setStyleSheet("font-size: 20px;")
        info_layout.addWidget(self.username_label)
        
        # Status badge
        status_layout = QHBoxLayout()
        status_text = "Active" if self.current_user.is_active else "Disabled"
        status_color = "#4CAF50" if self.current_user.is_active else "#f44336"
        status_badge = QLabel(f"  {status_text}  ")
        status_badge.setStyleSheet(f"""
            background-color: {status_color};
            color: white;
            border-radius: 10px;
            padding: 3px 10px;
            font-size: 11px;
            font-weight: bold;
        """)
        status_layout.addWidget(status_badge)
        status_layout.addStretch()
        info_layout.addLayout(status_layout)
        
        header_layout.addLayout(info_layout)
        header_layout.addStretch()
        
        card_layout.addLayout(header_layout)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("background-color: #e0e0e0;")
        card_layout.addWidget(divider)
        
        # Details grid
        details_layout = QVBoxLayout()
        details_layout.setSpacing(10)
        
        # User ID
        id_layout = QHBoxLayout()
        id_layout.addWidget(QLabel("<b>User ID:</b>"))
        id_layout.addWidget(QLabel(str(self.current_user.id)))
        id_layout.addStretch()
        details_layout.addLayout(id_layout)
        
        # Fingerprint status
        fp_layout = QHBoxLayout()
        fp_layout.addWidget(QLabel("<b>Fingerprint:</b>"))
        has_fp = self.current_user.fingerprint_template is not None
        fp_text = "Enrolled" if has_fp else "Not Enrolled"
        fp_color = "#4CAF50" if has_fp else "#ff9800"
        fp_label = QLabel(fp_text)
        fp_label.setStyleSheet(f"color: {fp_color}; font-weight: bold;")
        fp_layout.addWidget(fp_label)
        fp_layout.addStretch()
        details_layout.addLayout(fp_layout)
        
        # Created date
        created_layout = QHBoxLayout()
        created_layout.addWidget(QLabel("<b>Created:</b>"))
        created_str = self.current_user.created_at.strftime("%Y-%m-%d %H:%M") if self.current_user.created_at else "Unknown"
        created_layout.addWidget(QLabel(created_str))
        created_layout.addStretch()
        details_layout.addLayout(created_layout)
        
        card_layout.addLayout(details_layout)
        
        # Enroll button (only if not enrolled)
        if not has_fp:
            card_layout.addSpacing(20)
            enroll_btn = QPushButton("Enroll Fingerprint")
            enroll_btn.clicked.connect(self.on_enroll)
            card_layout.addWidget(enroll_btn)
        
        card.setLayout(card_layout)
        layout.addWidget(card)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def refresh_user_data(self):
        """Refresh user data from database."""
        refreshed_user = self.db.get_user_by_username(self.current_user.username)
        if refreshed_user:
            self.current_user = refreshed_user
            # Clear and rebuild UI
            while self.layout().count():
                child = self.layout().takeAt(0)
                if child.widget():
                    child.widget().deleteLater()
            self.init_ui()
    
    def on_enroll(self):
        """Open fingerprint enrollment dialog."""
        dialog = FingerprintEnrollmentDialog(self.current_user, self)
        if dialog.exec_() == FingerprintEnrollmentDialog.Accepted:
            self.refresh_user_data()


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from fingerprint_login.database import Database
    
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    # Get first user for testing
    db = Database()
    db.init_database()
    users = db.get_all_users()
    
    if users:
        widget = ProfileWidget(users[0])
        widget.show()
        sys.exit(app.exec_())
    else:
        print("No users found")
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/profile_widget.py
git commit -m "feat: add profile widget with user info display"
```

---

### Task 8: Create Fingerprint Enrollment Dialog

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/fingerprint_dialog.py`

- [ ] **Step 1: Create fingerprint enrollment dialog with visual feedback**

Create `/home/schuyler/code/fingerprint_login/gui/fingerprint_dialog.py`:

```python
"""Fingerprint enrollment dialog with visual feedback."""
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QProgressBar, QMessageBox
)
from PyQt5.QtCore import Qt, pyqtSignal
from fingerprint_login.models import User
from fingerprint_login.database import Database
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.gui.worker_thread import FingerprintEnrollmentWorker


class FingerprintEnrollmentDialog(QDialog):
    """Dialog for enrolling fingerprint with visual feedback."""
    
    enrollment_complete = pyqtSignal()
    
    def __init__(self, user: User, parent=None):
        """Initialize enrollment dialog.
        
        Args:
            user: User to enroll fingerprint for
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.user = user
        self.db = Database()
        self.fp_device = None
        self.worker = None
        
        self.init_ui()
        self.setWindowTitle("Fingerprint Enrollment")
        self.setFixedSize(500, 400)
        self.setModal(True)
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 30, 40, 30)
        
        # Title
        title = QLabel("🔐 Fingerprint Enrollment")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Instructions
        self.instruction_label = QLabel(
            "You will need to scan your finger 3 times to complete enrollment."
        )
        self.instruction_label.setWordWrap(True)
        self.instruction_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.instruction_label)
        
        layout.addSpacing(20)
        
        # Status icon
        self.status_icon = QLabel("👆")
        self.status_icon.setStyleSheet("font-size: 72px;")
        self.status_icon.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_icon)
        
        # Current step label
        self.step_label = QLabel("Ready to start")
        self.step_label.setAlignment(Qt.AlignCenter)
        self.step_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2196F3;")
        layout.addWidget(self.step_label)
        
        # Progress bar
        self.progress = QProgressBar()
        self.progress.setRange(0, 3)
        self.progress.setValue(0)
        self.progress.setTextVisible(True)
        self.progress.setFormat("Scan %v of %m")
        layout.addWidget(self.progress)
        
        # Status message
        self.status_label = QLabel("Click Start to begin enrollment")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #666666;")
        layout.addWidget(self.status_label)
        
        layout.addStretch()
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_button)
        
        button_layout.addStretch()
        
        self.start_button = QPushButton("Start Enrollment")
        self.start_button.clicked.connect(self.on_start)
        button_layout.addWidget(self.start_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def on_start(self):
        """Start fingerprint enrollment process."""
        self.start_button.setEnabled(False)
        self.start_button.setText("Enrolling...")
        
        try:
            # Initialize fingerprint device
            self.fp_device = FingerprintDevice()
            self.fp_device.init()
            self.fp_device.open_device()
            self.fp_device.init_database()
            
            # Update UI
            self.step_label.setText("Scan 1 of 3")
            self.status_label.setText("Place your finger on the scanner...")
            self.status_icon.setText("👆")
            
            # Start enrollment worker
            self.worker = FingerprintEnrollmentWorker(self.fp_device, self)
            self.worker.enrollment_complete.connect(self.on_enrollment_complete)
            self.worker.enrollment_error.connect(self.on_enrollment_error)
            self.worker.start()
            
        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"Failed to initialize fingerprint device:\n{str(e)}"
            )
            self.cleanup()
            self.start_button.setEnabled(True)
            self.start_button.setText("Start Enrollment")
    
    def on_enrollment_complete(self, template: bytes):
        """Handle successful enrollment.
        
        Args:
            template: Fingerprint template bytes
        """
        # Save to database
        success = self.db.update_user_fingerprint(self.user.id, template)
        
        if success:
            self.progress.setValue(3)
            self.step_label.setText("✓ Complete")
            self.step_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #4CAF50;")
            self.status_icon.setText("✅")
            self.status_label.setText("Fingerprint enrolled successfully!")
            self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")
            
            self.cancel_button.setText("Close")
            self.start_button.hide()
            
            self.enrollment_complete.emit()
            self.accept()
        else:
            QMessageBox.critical(
                self, "Error",
                "Failed to save fingerprint to database"
            )
            self.cleanup()
            self.start_button.setEnabled(True)
            self.start_button.setText("Retry")
    
    def on_enrollment_error(self, error: str):
        """Handle enrollment error.
        
        Args:
            error: Error message
        """
        self.step_label.setText("✗ Failed")
        self.step_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #f44336;")
        self.status_icon.setText("❌")
        self.status_label.setText(f"Error: {error}")
        self.status_label.setStyleSheet("color: #f44336;")
        
        self.cleanup()
        self.start_button.setEnabled(True)
        self.start_button.setText("Retry")
    
    def cleanup(self):
        """Cleanup resources."""
        if self.worker and self.worker.isRunning():
            self.worker.stop()
        if self.fp_device:
            self.fp_device.cleanup()
            self.fp_device = None
    
    def closeEvent(self, event):
        """Handle dialog close."""
        self.cleanup()
        event.accept()


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from fingerprint_login.database import Database
    
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    # Get first user for testing
    db = Database()
    db.init_database()
    users = db.get_all_users()
    
    if users:
        dialog = FingerprintEnrollmentDialog(users[0])
        dialog.exec_()
    else:
        print("No users found")
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/fingerprint_dialog.py
git commit -m "feat: add fingerprint enrollment dialog with visual feedback"
```

---

### Task 9: Create Activity Logs Widget

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/logs_widget.py`

- [ ] **Step 1: Create activity logs widget with table view**

Create `/home/schuyler/code/fingerprint_login/gui/logs_widget.py`:

```python
"""Activity logs widget to display login attempt history."""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QMessageBox
)
from PyQt5.QtCore import Qt
from fingerprint_login.models import User
from fingerprint_login.database import Database


class LogsWidget(QWidget):
    """Widget displaying activity logs for a user."""
    
    def __init__(self, user: User, parent=None):
        """Initialize logs widget.
        
        Args:
            user: User to display logs for
            parent: Parent widget
        """
        super().__init__(parent)
        
        self.user = user
        self.db = Database()
        
        self.init_ui()
        self.refresh_logs()
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Activity Logs")
        title.setObjectName("title")
        layout.addWidget(title)
        
        # Filter bar
        filter_layout = QHBoxLayout()
        
        filter_label = QLabel("Filter:")
        filter_layout.addWidget(filter_label)
        
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Success Only", "Failed Only"])
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        filter_layout.addWidget(self.filter_combo)
        
        filter_layout.addStretch()
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh_logs)
        filter_layout.addWidget(refresh_btn)
        
        export_btn = QPushButton("📥 Export")
        export_btn.clicked.connect(self.on_export)
        filter_layout.addWidget(export_btn)
        
        layout.addLayout(filter_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            "Time", "Success", "Reason", "IP Address", "Details"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
            }
            QTableWidget::item {
                padding: 10px;
            }
            QTableWidget::item:selected {
                background-color: #E3F2FD;
            }
        """)
        
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def refresh_logs(self):
        """Refresh logs from database."""
        try:
            attempts = self.db.get_recent_login_attempts(self.user.id, limit=100)
            self.populate_table(attempts)
        except Exception as e:
            QMessageBox.warning(
                self, "Error",
                f"Failed to load activity logs:\n{str(e)}"
            )
    
    def populate_table(self, attempts):
        """Populate table with log data.
        
        Args:
            attempts: List of attempt records
        """
        self.table.setRowCount(len(attempts))
        
        for row, attempt in enumerate(attempts):
            # Time
            time_str = attempt.get("attempt_time", "Unknown")
            if time_str and isinstance(time_str, str):
                # Format: 2025-03-23 10:30:00
                time_str = time_str[:19]  # Remove microseconds
            time_item = QTableWidgetItem(str(time_str))
            time_item.setFlags(time_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, time_item)
            
            # Success
            success = attempt.get("success", False)
            success_text = "✓ Success" if success else "✗ Failed"
            success_item = QTableWidgetItem(success_text)
            success_item.setFlags(success_item.flags() & ~Qt.ItemIsEditable)
            if success:
                success_item.setForeground(Qt.green)
            else:
                success_item.setForeground(Qt.red)
            self.table.setItem(row, 1, success_item)
            
            # Reason
            reason = attempt.get("failure_reason", "-")
            if reason is None:
                reason = "-"
            reason_item = QTableWidgetItem(str(reason))
            reason_item.setFlags(reason_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 2, reason_item)
            
            # IP Address
            ip = attempt.get("ip_address", "-")
            if ip is None:
                ip = "-"
            ip_item = QTableWidgetItem(str(ip))
            ip_item.setFlags(ip_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 3, ip_item)
            
            # Details
            details = "Login attempt"
            if not success and reason:
                details = f"Failed: {reason}"
            details_item = QTableWidgetItem(details)
            details_item.setFlags(details_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 4, details_item)
    
    def on_filter_changed(self, filter_text):
        """Handle filter selection change."""
        try:
            attempts = self.db.get_recent_login_attempts(self.user.id, limit=100)
            
            if filter_text == "Success Only":
                attempts = [a for a in attempts if a.get("success")]
            elif filter_text == "Failed Only":
                attempts = [a for a in attempts if not a.get("success")]
            
            self.populate_table(attempts)
        except Exception as e:
            QMessageBox.warning(
                self, "Error",
                f"Failed to filter logs:\n{str(e)}"
            )
    
    def on_export(self):
        """Export logs to CSV file."""
        from PyQt5.QtWidgets import QFileDialog
        import csv
        
        filename, _ = QFileDialog.getSaveFileName(
            self, "Export Logs",
            f"activity_logs_{self.user.username}.csv",
            "CSV Files (*.csv)"
        )
        
        if filename:
            try:
                attempts = self.db.get_recent_login_attempts(self.user.id, limit=100)
                
                with open(filename, 'w', newline='') as f:
                    writer = csv.writer(f)
                    writer.writerow(['Time', 'Success', 'Reason', 'IP Address'])
                    
                    for attempt in attempts:
                        writer.writerow([
                            attempt.get('attempt_time', ''),
                            'Success' if attempt.get('success') else 'Failed',
                            attempt.get('failure_reason', ''),
                            attempt.get('ip_address', '')
                        ])
                
                QMessageBox.information(
                    self, "Export Complete",
                    f"Logs exported to:\n{filename}"
                )
            except Exception as e:
                QMessageBox.critical(
                    self, "Export Failed",
                    f"Failed to export logs:\n{str(e)}"
                )


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    from fingerprint_login.database import Database
    
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    # Get first user for testing
    db = Database()
    db.init_database()
    users = db.get_all_users()
    
    if users:
        widget = LogsWidget(users[0])
        widget.show()
        sys.exit(app.exec_())
    else:
        print("No users found")
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/logs_widget.py
git commit -m "feat: add activity logs widget with filter and export"
```

---

### Task 10: Create Admin Panel

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/admin_panel.py`

- [ ] **Step 1: Create admin panel for user management**

Create `/home/schuyler/code/fingerprint_login/gui/admin_panel.py`:

```python
"""Admin panel for user management."""
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QHeaderView, QLineEdit, QMessageBox, QComboBox
)
from PyQt5.QtCore import Qt
from datetime import datetime
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager


class AdminPanel(QWidget):
    """Admin panel for managing users."""
    
    def __init__(self, parent=None):
        """Initialize admin panel."""
        super().__init__(parent)
        
        self.db = Database()
        self.auth = AuthManager(self.db)
        
        self.init_ui()
        self.refresh_users()
    
    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(30, 30, 30, 30)
        
        # Title
        title = QLabel("Admin Panel")
        title.setObjectName("title")
        layout.addWidget(title)
        
        subtitle = QLabel("Manage users and accounts")
        subtitle.setObjectName("subtitle")
        layout.addWidget(subtitle)
        
        # Toolbar
        toolbar = QHBoxLayout()
        
        # Search
        search_label = QLabel("Search:")
        toolbar.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Username...")
        self.search_input.returnPressed.connect(self.on_search)
        toolbar.addWidget(self.search_input)
        
        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.on_search)
        toolbar.addWidget(search_btn)
        
        toolbar.addStretch()
        
        # Filter
        filter_label = QLabel("Show:")
        toolbar.addWidget(filter_label)
        
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All Users", "Active Only", "Disabled Only", "Locked Only"])
        self.filter_combo.currentTextChanged.connect(self.on_filter_changed)
        toolbar.addWidget(self.filter_combo)
        
        toolbar.addSpacing(20)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh_users)
        toolbar.addWidget(refresh_btn)
        
        layout.addLayout(toolbar)
        
        # Users table
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Username", "Status", "Fingerprint", "Actions"
        ])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
            }
            QTableWidget::item {
                padding: 10px;
            }
        """)
        
        layout.addWidget(self.table)
        
        self.setLayout(layout)
    
    def refresh_users(self):
        """Refresh users list from database."""
        try:
            users = self.db.get_all_users()
            self.all_users = users  # Store for filtering
            self.populate_table(users)
        except Exception as e:
            QMessageBox.warning(
                self, "Error",
                f"Failed to load users:\n{str(e)}"
            )
    
    def populate_table(self, users):
        """Populate table with user data.
        
        Args:
            users: List of User objects
        """
        self.table.setRowCount(len(users))
        
        for row, user in enumerate(users):
            # ID
            id_item = QTableWidgetItem(str(user.id))
            id_item.setFlags(id_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 0, id_item)
            
            # Username
            username_item = QTableWidgetItem(user.username)
            username_item.setFlags(username_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 1, username_item)
            
            # Status
            status = "Active" if user.is_active else "Disabled"
            try:
                if self.db.is_user_locked(user.id):
                    status = "🔒 Locked"
            except:
                pass
            
            status_item = QTableWidgetItem(status)
            status_item.setFlags(status_item.flags() & ~Qt.ItemIsEditable)
            if "Locked" in status:
                status_item.setForeground(Qt.red)
            elif user.is_active:
                status_item.setForeground(Qt.green)
            else:
                status_item.setForeground(Qt.gray)
            self.table.setItem(row, 2, status_item)
            
            # Fingerprint
            has_fp = "✓ Enrolled" if user.fingerprint_template else "✗ None"
            fp_item = QTableWidgetItem(has_fp)
            fp_item.setFlags(fp_item.flags() & ~Qt.ItemIsEditable)
            self.table.setItem(row, 3, fp_item)
            
            # Actions
            actions_widget = QWidget()
            actions_layout = QHBoxLayout()
            actions_layout.setContentsMargins(5, 2, 5, 2)
            
            # Unlock button (if locked)
            try:
                if self.db.is_user_locked(user.id):
                    unlock_btn = QPushButton("Unlock")
                    unlock_btn.setProperty("user_id", user.id)
                    unlock_btn.clicked.connect(self.on_unlock)
                    actions_layout.addWidget(unlock_btn)
            except:
                pass
            
            # Enable/Disable button
            if user.is_active:
                disable_btn = QPushButton("Disable")
                disable_btn.setProperty("user_id", user.id)
                disable_btn.clicked.connect(self.on_disable)
                actions_layout.addWidget(disable_btn)
            else:
                enable_btn = QPushButton("Enable")
                enable_btn.setProperty("user_id", user.id)
                enable_btn.clicked.connect(self.on_enable)
                actions_layout.addWidget(enable_btn)
            
            # Reset fingerprint button
            reset_btn = QPushButton("Reset FP")
            reset_btn.setProperty("user_id", user.id)
            reset_btn.clicked.connect(self.on_reset_fingerprint)
            actions_layout.addWidget(reset_btn)
            
            actions_layout.addStretch()
            actions_widget.setLayout(actions_layout)
            self.table.setCellWidget(row, 4, actions_widget)
    
    def on_search(self):
        """Handle search button click."""
        search_text = self.search_input.text().strip().lower()
        if search_text:
            filtered = [
                u for u in self.all_users
                if search_text in u.username.lower()
            ]
            self.populate_table(filtered)
        else:
            self.populate_table(self.all_users)
    
    def on_filter_changed(self, filter_text):
        """Handle filter selection change."""
        users = self.all_users
        
        if filter_text == "Active Only":
            users = [u for u in users if u.is_active]
        elif filter_text == "Disabled Only":
            users = [u for u in users if not u.is_active]
        elif filter_text == "Locked Only":
            users = [
                u for u in users
                if self.db.is_user_locked(u.id)
            ]
        
        self.populate_table(users)
    
    def on_unlock(self):
        """Handle unlock button click."""
        btn = self.sender()
        user_id = btn.property("user_id")
        
        reply = QMessageBox.question(
            self, "Confirm Unlock",
            "Are you sure you want to unlock this user account?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                if self.auth.unlock_account(user_id):
                    QMessageBox.information(
                        self, "Success",
                        "User account has been unlocked"
                    )
                    self.refresh_users()
                else:
                    QMessageBox.information(
                        self, "Info",
                        "User was not locked"
                    )
            except Exception as e:
                QMessageBox.critical(
                    self, "Error",
                    f"Failed to unlock user:\n{str(e)}"
                )
    
    def on_disable(self):
        """Handle disable button click."""
        btn = self.sender()
        user_id = btn.property("user_id")
        
        reply = QMessageBox.question(
            self, "Confirm Disable",
            "Are you sure you want to disable this user account?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                if self.db.disable_user(user_id):
                    QMessageBox.information(
                        self, "Success",
                        "User account has been disabled"
                    )
                    self.refresh_users()
                else:
                    QMessageBox.warning(
                        self, "Error",
                        "Failed to disable user"
                    )
            except Exception as e:
                QMessageBox.critical(
                    self, "Error",
                    f"Failed to disable user:\n{str(e)}"
                )
    
    def on_enable(self):
        """Handle enable button click."""
        btn = self.sender()
        user_id = btn.property("user_id")
        
        try:
            if self.db.enable_user(user_id):
                QMessageBox.information(
                    self, "Success",
                    "User account has been enabled"
                )
                self.refresh_users()
            else:
                QMessageBox.warning(
                    self, "Error",
                    "Failed to enable user"
                )
        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"Failed to enable user:\n{str(e)}"
            )
    
    def on_reset_fingerprint(self):
        """Handle reset fingerprint button click."""
        btn = self.sender()
        user_id = btn.property("user_id")
        
        reply = QMessageBox.question(
            self, "Confirm Reset",
            "Are you sure you want to reset this user's fingerprint?\\n"
            "They will need to re-enroll.",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # Save empty template
                if self.db.update_user_fingerprint(user_id, None):
                    QMessageBox.information(
                        self, "Success",
                        "Fingerprint has been reset"
                    )
                    self.refresh_users()
                else:
                    QMessageBox.warning(
                        self, "Error",
                        "Failed to reset fingerprint"
                    )
            except Exception as e:
                QMessageBox.critical(
                    self, "Error",
                    f"Failed to reset fingerprint:\n{str(e)}"
                )


if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    from fingerprint_login.gui.styles import get_application_stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    panel = AdminPanel()
    panel.show()
    sys.exit(app.exec_())
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/admin_panel.py
git commit -m "feat: add admin panel with user management"
```

---

## Phase 5: Entry Point and Final Integration

### Task 11: Create GUI Entry Point

**Files:**
- Create: `/home/schuyler/code/fingerprint_login/gui/run_gui.py`

- [ ] **Step 1: Create main entry point for GUI application**

Create `/home/schuyler/code/fingerprint_login/gui/run_gui.py`:

```python
#!/usr/bin/env python3
"""Entry point for fingerprint login GUI application."""
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from fingerprint_login.database import Database
from fingerprint_login.gui.styles import get_application_stylesheet
from fingerprint_login.gui.login_dialog import LoginDialog
from fingerprint_login.gui.main_window import MainWindow


def main():
    """Main entry point for GUI application."""
    # Initialize database
    db = Database()
    db.init_database()
    
    # Create Qt application
    app = QApplication(sys.argv)
    app.setApplicationName("Fingerprint Login System")
    app.setApplicationVersion("1.0.0")
    
    # Enable high DPI scaling
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    # Set global stylesheet
    app.setStyleSheet(get_application_stylesheet())
    
    # Show login dialog
    login_dialog = LoginDialog()
    
    if login_dialog.exec_() == LoginDialog.Accepted:
        # Get authenticated user
        user = login_dialog.get_authenticated_user()
        
        if user:
            # Show main window
            main_window = MainWindow(user)
            main_window.show()
            
            # Run application
            sys.exit(app.exec_())
    else:
        # User cancelled login
        print("Login cancelled")
        sys.exit(0)


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Make executable and create launcher script**

```bash
chmod +x /home/schuyler/code/fingerprint_login/gui/run_gui.py
```

Create `/home/schuyler/code/launch_gui.sh`:

```bash
#!/bin/bash
# Launcher script for fingerprint login GUI

# Set library path for fingerprint SDK
export LD_LIBRARY_PATH=/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs:$LD_LIBRARY_PATH

# Change to the code directory
cd /home/schuyler/code

# Run the GUI application
python3 -m fingerprint_login.gui.run_gui
```

Make it executable:

```bash
chmod +x /home/schuyler/code/launch_gui.sh
```

- [ ] **Step 3: Commit**

```bash
cd /home/schuyler/code
git add fingerprint_login/gui/run_gui.py launch_gui.sh
git commit -m "feat: add GUI entry point and launcher script"
```

---

### Task 12: Create GUI README Documentation

**Files:**
- Modify: `/home/schuyler/code/README.md`

- [ ] **Step 1: Add GUI section to README**

Add to `/home/schuyler/code/README.md` after the Usage section:

```markdown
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
```

- [ ] **Step 2: Commit**

```bash
cd /home/schuyler/code
git add README.md
git commit -m "docs: add GUI documentation to README"
```

---

## Phase 6: Testing and Verification

### Task 13: Verify All Components Work

**Files:**
- Test: All GUI files

- [ ] **Step 1: Test imports work correctly**

```bash
cd /home/schuyler/code
python3 -c "from fingerprint_login.gui.styles import get_application_stylesheet; print('✓ styles')"
python3 -c "from fingerprint_login.gui.worker_thread import FingerprintEnrollmentWorker; print('✓ worker_thread')"
python3 -c "from fingerprint_login.gui.login_dialog import LoginDialog; print('✓ login_dialog')"
python3 -c "from fingerprint_login.gui.register_dialog import RegisterDialog; print('✓ register_dialog')"
python3 -c "from fingerprint_login.gui.main_window import MainWindow; print('✓ main_window')"
python3 -c "from fingerprint_login.gui.profile_widget import ProfileWidget; print('✓ profile_widget')"
python3 -c "from fingerprint_login.gui.fingerprint_dialog import FingerprintEnrollmentDialog; print('✓ fingerprint_dialog')"
python3 -c "from fingerprint_login.gui.logs_widget import LogsWidget; print('✓ logs_widget')"
python3 -c "from fingerprint_login.gui.admin_panel import AdminPanel; print('✓ admin_panel')"
python3 -c "from fingerprint_login.gui.run_gui import main; print('✓ run_gui')"
```

Expected: All 9 checks print ✓

- [ ] **Step 2: Run existing tests to ensure no regressions**

```bash
cd /home/schuyler/code
python3 -m pytest tests/ -v --tb=short 2>&1 | tail -20
```

Expected: All 62 tests pass

- [ ] **Step 3: Verify GUI can be launched (without hardware)**

```bash
cd /home/schuyler/code
# Test that GUI starts (will show login dialog, cancel it)
timeout 3 python3 -m fingerprint_login.gui.run_gui 2>&1 || true
```

Expected: No import errors or crashes

- [ ] **Step 4: Final commit**

```bash
cd /home/schuyler/code
git log --oneline -5
```

Expected: Shows recent commits including GUI files

---

## Summary

This implementation plan creates a complete PyQt5 GUI with:

1. **11 GUI files** in `fingerprint_login/gui/`
2. **Wrapper architecture** - uses existing backend without modifications
3. **7 screens**: Login, Register, Main (with sidebar), Profile, Fingerprint Enrollment, Logs, Admin Panel
4. **Features**: Two-factor auth, password strength, visual enrollment feedback, activity logs, user management
5. **Threading**: Worker threads for non-blocking fingerprint operations
6. **Styling**: Complete QSS stylesheet with modern design

**Total Tasks:** 13  
**Estimated Time:** 3-4 hours  
**Dependencies:** PyQt5, existing fingerprint_login modules

---

## Execution Notes

1. Each task is independent and can be tested separately
2. Tasks 1-3 are foundation (structure, styles, workers)
3. Tasks 4-5 are authentication (login, register)
4. Tasks 6-10 are main interface (main window, content widgets)
5. Tasks 11-13 are integration (entry point, docs, verification)

**Recommended execution order:** Sequential (Task 1 → Task 13)
