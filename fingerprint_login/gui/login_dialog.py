"""Login dialog for fingerprint login system."""

from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QApplication,
)
from PyQt5.QtCore import Qt, pyqtSignal
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import (
    AuthenticationError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError,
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
        self.setFixedSize(550, 550)

    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)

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

        layout.addSpacing(30)

        # Username
        username_label = QLabel("Username:")
        layout.addWidget(username_label)

        self.username_input = QLineEdit()
        self.username_input.setObjectName("login_input")
        self.username_input.setPlaceholderText("Username")
        self.username_input.setMinimumWidth(350)
        self.username_input.setMaximumWidth(400)
        self.username_input.setMinimumHeight(44)
        layout.addWidget(self.username_input)

        # Password
        password_label = QLabel("Password:")
        layout.addWidget(password_label)

        self.password_input = QLineEdit()
        self.password_input.setObjectName("login_input")
        self.password_input.setPlaceholderText("Password")
        self.password_input.setMinimumWidth(350)
        self.password_input.setMaximumWidth(400)
        self.password_input.setMinimumHeight(44)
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

        # Register link (below login button)
        register_layout = QHBoxLayout()
        register_layout.setAlignment(Qt.AlignCenter)
        register_label = QLabel("Don't have an account?")
        register_layout.addWidget(register_label)

        self.register_button = QPushButton("Register")
        self.register_button.setObjectName("link")
        self.register_button.clicked.connect(self.on_register)
        register_layout.addWidget(self.register_button)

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
            self,
            "Fingerprint Verification",
            "Password accepted. Please scan your fingerprint to continue.",
            QMessageBox.Ok | QMessageBox.Cancel,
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
