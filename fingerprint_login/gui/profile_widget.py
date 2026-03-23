"""Profile widget to display user information."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QFrame,
    QMessageBox,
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
        created_str = (
            self.current_user.created_at.strftime("%Y-%m-%d %H:%M")
            if self.current_user.created_at
            else "Unknown"
        )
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
