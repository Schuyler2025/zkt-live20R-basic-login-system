"""Activity logs widget to display login attempt history."""

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QComboBox,
    QMessageBox,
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

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.refresh_logs)
        filter_layout.addWidget(refresh_btn)

        export_btn = QPushButton("Export")
        export_btn.clicked.connect(self.on_export)
        filter_layout.addWidget(export_btn)

        layout.addLayout(filter_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(
            ["Time", "Success", "Reason", "IP Address", "Details"]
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
                self, "Error", f"Failed to load activity logs:\n{str(e)}"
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
            success_text = "Success" if success else "Failed"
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
            QMessageBox.warning(self, "Error", f"Failed to filter logs:\n{str(e)}")

    def on_export(self):
        """Export logs to CSV file."""
        from PyQt5.QtWidgets import QFileDialog
        import csv

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Export Logs",
            f"activity_logs_{self.user.username}.csv",
            "CSV Files (*.csv)",
        )

        if filename:
            try:
                attempts = self.db.get_recent_login_attempts(self.user.id, limit=100)

                with open(filename, "w", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Time", "Success", "Reason", "IP Address"])

                    for attempt in attempts:
                        writer.writerow(
                            [
                                attempt.get("attempt_time", ""),
                                "Success" if attempt.get("success") else "Failed",
                                attempt.get("failure_reason", ""),
                                attempt.get("ip_address", ""),
                            ]
                        )

                QMessageBox.information(
                    self, "Export Complete", f"Logs exported to:\n{filename}"
                )
            except Exception as e:
                QMessageBox.critical(
                    self, "Export Failed", f"Failed to export logs:\n{str(e)}"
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
