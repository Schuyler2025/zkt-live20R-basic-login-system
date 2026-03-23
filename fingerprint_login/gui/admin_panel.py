"""Admin panel for user management."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QLineEdit,
    QMessageBox,
    QComboBox,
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
        self.filter_combo.addItems(
            ["All Users", "Active Only", "Disabled Only", "Locked Only"]
        )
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
        self.table.setHorizontalHeaderLabels(
            ["ID", "Username", "Status", "Fingerprint", "Actions"]
        )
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
            QMessageBox.warning(self, "Error", f"Failed to load users:\n{str(e)}")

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
            filtered = [u for u in self.all_users if search_text in u.username.lower()]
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
            users = [u for u in users if self.db.is_user_locked(u.id)]

        self.populate_table(users)

    def on_unlock(self):
        """Handle unlock button click."""
        btn = self.sender()
        user_id = btn.property("user_id")

        reply = QMessageBox.question(
            self,
            "Confirm Unlock",
            "Are you sure you want to unlock this user account?",
            QMessageBox.Yes | QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                if self.auth.unlock_account(user_id):
                    QMessageBox.information(
                        self, "Success", "User account has been unlocked"
                    )
                    self.refresh_users()
                else:
                    QMessageBox.information(self, "Info", "User was not locked")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to unlock user:\n{str(e)}")

    def on_disable(self):
        """Handle disable button click."""
        btn = self.sender()
        user_id = btn.property("user_id")

        reply = QMessageBox.question(
            self,
            "Confirm Disable",
            "Are you sure you want to disable this user account?",
            QMessageBox.Yes | QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                if self.db.disable_user(user_id):
                    QMessageBox.information(
                        self, "Success", "User account has been disabled"
                    )
                    self.refresh_users()
                else:
                    QMessageBox.warning(self, "Error", "Failed to disable user")
            except Exception as e:
                QMessageBox.critical(
                    self, "Error", f"Failed to disable user:\n{str(e)}"
                )

    def on_enable(self):
        """Handle enable button click."""
        btn = self.sender()
        user_id = btn.property("user_id")

        try:
            if self.db.enable_user(user_id):
                QMessageBox.information(
                    self, "Success", "User account has been enabled"
                )
                self.refresh_users()
            else:
                QMessageBox.warning(self, "Error", "Failed to enable user")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to enable user:\n{str(e)}")

    def on_reset_fingerprint(self):
        """Handle reset fingerprint button click."""
        btn = self.sender()
        user_id = btn.property("user_id")

        reply = QMessageBox.question(
            self,
            "Confirm Reset",
            "Are you sure you want to reset this user's fingerprint?\n"
            "They will need to re-enroll.",
            QMessageBox.Yes | QMessageBox.No,
        )

        if reply == QMessageBox.Yes:
            try:
                # Save empty template
                if self.db.update_user_fingerprint(user_id, None):
                    QMessageBox.information(
                        self, "Success", "Fingerprint has been reset"
                    )
                    self.refresh_users()
                else:
                    QMessageBox.warning(self, "Error", "Failed to reset fingerprint")
            except Exception as e:
                QMessageBox.critical(
                    self, "Error", f"Failed to reset fingerprint:\n{str(e)}"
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
