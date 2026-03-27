"""Registration dialog for fingerprint login system."""

from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QWidget,
    QSizePolicy,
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
        self.setFixedSize(600, 700)

    def init_ui(self):
        """Initialize UI components."""
        layout = QVBoxLayout()
        layout.setSpacing(24)
        layout.setContentsMargins(60, 60, 60, 60)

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

        layout.addSpacing(40)

        # Username
        username_label = QLabel("Username:")
        layout.addWidget(username_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setMinimumWidth(400)
        self.username_input.setStyleSheet("padding: 0px 15px; height: 50px; font-size: 14px;")
        layout.addWidget(self.username_input)

        # Password
        password_label = QLabel("Password:")
        layout.addWidget(password_label)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password (min 8 chars)")
        self.password_input.setMinimumWidth(400)
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet("padding: 0px 15px; height: 50px; font-size: 14px;")
        self.password_input.textChanged.connect(self.check_password_strength)
        layout.addWidget(self.password_input)

        # Password strength indicator
        strength_layout = QHBoxLayout()
        strength_layout.setSpacing(8)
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
        self.confirm_input.setPlaceholderText("Confirm password")
        self.confirm_input.setMinimumWidth(400)
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setStyleSheet("padding: 0px 15px; height: 50px; font-size: 14px;")
        layout.addWidget(self.confirm_input)

        # Error label
        self.error_label = QLabel("")
        self.error_label.setObjectName("error")
        self.error_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.error_label)

        layout.addSpacing(20)

        # Register button
        self.register_button = QPushButton("Register")
        self.register_button.clicked.connect(self.on_register)
        layout.addWidget(self.register_button)

        layout.addSpacing(30)

        # Back to login link container
        back_container = QWidget()
        back_container.setMinimumWidth(400)
        back_container_layout = QHBoxLayout(back_container)
        back_container_layout.setAlignment(Qt.AlignCenter)
        back_container_layout.setSpacing(12)
        back_container_layout.setContentsMargins(0, 0, 0, 0)
        
        back_label = QLabel("Already have an account?")
        back_label.setAlignment(Qt.AlignVCenter | Qt.AlignRight)
        back_container_layout.addWidget(back_label)

        self.back_button = QPushButton("Back to Login")
        self.back_button.setObjectName("register_link")
        self.back_button.clicked.connect(self.reject)
        self.back_button.setFlat(True)
        self.back_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.back_button.setStyleSheet(
            """
            QPushButton#register_link {
                background-color: transparent;
                color: #2196F3;
                border: none;
                padding: 0;
                margin: 0;
                min-width: 0;
                min-height: 0;
                font-weight: normal;
                text-decoration: underline;
            }
            QPushButton#register_link:hover {
                background-color: transparent;
                color: #1976D2;
            }
            """
        )
        back_container_layout.addWidget(self.back_button)

        layout.addWidget(back_container)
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
                self,
                "Registration Successful",
                f"User '{username}' registered successfully!\n\n"
                "Would you like to enroll a fingerprint now?",
                QMessageBox.Yes | QMessageBox.No,
            )

            if reply == QMessageBox.Yes:
                # Open fingerprint enrollment dialog
                from fingerprint_login.gui.fingerprint_dialog import (
                    FingerprintEnrollmentDialog,
                )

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
