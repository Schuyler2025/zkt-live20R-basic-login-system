"""Fingerprint enrollment dialog with visual feedback."""

from PyQt5.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QProgressBar,
    QMessageBox,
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
        self.step_label.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #2196F3;"
        )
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
                self, "Error", f"Failed to initialize fingerprint device:\n{str(e)}"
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
            self.step_label.setStyleSheet(
                "font-size: 16px; font-weight: bold; color: #4CAF50;"
            )
            self.status_icon.setText("✅")
            self.status_label.setText("Fingerprint enrolled successfully!")
            self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold;")

            self.cancel_button.setText("Close")
            self.start_button.hide()

            self.enrollment_complete.emit()
            self.accept()
        else:
            QMessageBox.critical(
                self, "Error", "Failed to save fingerprint to database"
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
        self.step_label.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #f44336;"
        )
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
