"""Regression tests for the registration dialog layout."""

import os
import unittest
from unittest.mock import patch

from PyQt5.QtWidgets import QApplication, QLabel, QPushButton

from fingerprint_login.gui.login_dialog import LoginDialog
from fingerprint_login.gui.register_dialog import RegisterDialog
from fingerprint_login.gui.styles import get_application_stylesheet


os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class RegisterDialogLayoutTests(unittest.TestCase):
    """Verify registration-specific layout behavior."""

    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyleSheet(get_application_stylesheet())

    @patch("fingerprint_login.gui.register_dialog.AuthManager")
    @patch("fingerprint_login.gui.register_dialog.Database")
    def test_register_footer_link_stays_inline_with_prompt(
        self, mock_database, mock_auth_manager
    ):
        """The back-to-login link should render as inline text, not a full button."""
        dialog = RegisterDialog()
        dialog.show()
        self.app.processEvents()

        footer_prompt = None
        for label in dialog.findChildren(QLabel):
            if label.text() == "Already have an account?":
                footer_prompt = label
                break

        self.assertIsNotNone(footer_prompt)
        self.assertEqual(dialog.back_button.objectName(), "register_link")
        self.assertLessEqual(
            abs(footer_prompt.height() - dialog.back_button.height()),
            8,
        )

    def test_login_dialog_keeps_shared_link_style(self):
        """Registration fixes must not change the login dialog link setup."""
        dialog = LoginDialog()
        self.assertEqual(dialog.register_button.objectName(), "link")

    def test_login_inputs_use_login_specific_style(self):
        """Login inputs should use a dedicated style with stable height."""
        dialog = LoginDialog()

        self.assertEqual(dialog.username_input.objectName(), "login_input")
        self.assertEqual(dialog.password_input.objectName(), "login_input")
        self.assertGreaterEqual(dialog.username_input.minimumHeight(), 44)
        self.assertGreaterEqual(dialog.password_input.minimumHeight(), 44)


if __name__ == "__main__":
    unittest.main()
