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

    def __init__(
        self, fp_device: FingerprintDevice, stored_template: bytes, parent=None
    ):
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
