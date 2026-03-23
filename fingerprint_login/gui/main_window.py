"""Main application window with sidebar navigation."""

from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QLabel,
    QFrame,
    QStackedWidget,
    QMessageBox,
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
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)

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
        sidebar.setFixedWidth(260)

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
        username_label.setStyleSheet(
            "color: white; font-weight: bold; font-size: 14px;"
        )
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
            self,
            "Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No,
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
