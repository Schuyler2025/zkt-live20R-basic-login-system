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
