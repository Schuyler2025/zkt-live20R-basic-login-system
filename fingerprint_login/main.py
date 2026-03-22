"""Main CLI application for the fingerprint login system."""

import sys
import getpass
from typing import Optional
from fingerprint_login.database import Database
from fingerprint_login.auth import AuthManager
from fingerprint_login.fingerprint import FingerprintDevice
from fingerprint_login.exceptions import (
    AuthenticationError,
    InvalidCredentialsError,
    FingerprintMismatchError,
    AccountLockedError,
    UserNotFoundError,
    InactiveUserError,
    DeviceError,
    DeviceNotFoundError,
    DeviceInitError,
    CaptureTimeoutError,
)
from fingerprint_login.config import DATABASE_PATH


class LoginCLI:
    """Command-line interface for fingerprint login system."""

    def __init__(self):
        """Initialize CLI."""
        self.db = Database(DATABASE_PATH)
        self.auth = AuthManager(self.db)
        self.fp_device: Optional[FingerprintDevice] = None
        self.current_user = None

    def init_system(self) -> None:
        """Initialize database and fingerprint device."""
        # Initialize database
        self.db.init_database()
        print("Database initialized.")

        # Try to initialize fingerprint device (optional for some operations)
        try:
            self.fp_device = FingerprintDevice()
            self.fp_device.init()
            device_count = self.fp_device.get_device_count()
            if device_count > 0:
                print(f"Fingerprint device detected: {device_count} device(s)")
            else:
                print("Warning: No fingerprint device connected")
        except DeviceError as e:
            print(f"Warning: Fingerprint device not available: {e}")
            self.fp_device = None

    def run(self) -> None:
        """Main CLI loop."""
        self.init_system()

        print("\n" + "=" * 50)
        print("Fingerprint Login System")
        print("=" * 50 + "\n")

        while True:
            try:
                if self.current_user:
                    self._show_logged_in_menu()
                else:
                    self._show_main_menu()
            except KeyboardInterrupt:
                print("\n\nExiting...")
                self.cleanup()
                break
            except Exception as e:
                print(f"Error: {e}")

    def _show_main_menu(self) -> None:
        """Show menu for non-logged-in users."""
        print("\nMain Menu:")
        print("1. Login")
        print("2. Register")
        print("3. Admin Panel")
        print("4. Exit")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            self._login()
        elif choice == "2":
            self._register()
        elif choice == "3":
            self._admin_panel()
        elif choice == "4":
            self.cleanup()
            sys.exit(0)
        else:
            print("Invalid option")

    def _show_logged_in_menu(self) -> None:
        """Show menu for logged-in users."""
        print(f"\nWelcome, {self.current_user.username}!")
        print("\nOptions:")
        print("1. View Profile")
        print("2. Enroll Fingerprint (if not enrolled)")
        print("3. Logout")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            self._view_profile()
        elif choice == "2":
            self._enroll_fingerprint()
        elif choice == "3":
            self._logout()
        else:
            print("Invalid option")

    def _login(self) -> None:
        """Handle login process."""
        print("\n--- Login ---")
        username = input("Username: ").strip()

        if not username:
            print("Username is required")
            return

        try:
            # First factor: password
            password = getpass.getpass("Password: ")
            user = self.auth.authenticate(username, password)

            # Check if user has fingerprint enrolled
            if user.fingerprint_template:
                # Second factor: fingerprint
                if not self.fp_device:
                    print("Error: Fingerprint device required but not available")
                    return

                print("\nPassword accepted. Please verify your fingerprint.")
                self.fp_device.open_device()
                self.fp_device.init_database()

                try:
                    match = self.fp_device.verify(user.fingerprint_template)
                    if match:
                        print("Fingerprint verified!")
                        self.current_user = user
                        print(f"\nLogin successful! Welcome, {user.username}")
                    else:
                        print("Fingerprint verification failed")
                finally:
                    self.fp_device.close_database()
                    self.fp_device.close_device()
            else:
                # No fingerprint enrolled - password only
                print(f"\nLogin successful! Welcome, {user.username}")
                print("Note: Please enroll a fingerprint for enhanced security")
                self.current_user = user

        except UserNotFoundError:
            print("Login failed: Invalid credentials")
        except InactiveUserError:
            print("Login failed: Account is disabled")
        except AccountLockedError as e:
            print(f"Login failed: {e}")
        except InvalidCredentialsError:
            print("Login failed: Invalid credentials")
        except (DeviceError, CaptureTimeoutError) as e:
            print(f"Fingerprint error: {e}")

    def _register(self) -> None:
        """Handle user registration."""
        print("\n--- Register New User ---")

        username = input("Choose username: ").strip()
        if not username:
            print("Username is required")
            return

        # Check if username exists
        if self.db.get_user_by_username(username):
            print("Error: Username already exists")
            return

        password = getpass.getpass("Choose password (min 8 chars): ")
        password_confirm = getpass.getpass("Confirm password: ")

        if password != password_confirm:
            print("Error: Passwords do not match")
            return

        if len(password) < 8:
            print("Error: Password must be at least 8 characters")
            return

        try:
            user = self.auth.register_user(username, password)
            print(f"\nUser '{username}' registered successfully!")

            # Offer to enroll fingerprint
            enroll = input("Enroll fingerprint now? (y/n): ").strip().lower()
            if enroll == "y":
                if not self.fp_device:
                    print("Error: Fingerprint device not available")
                    return

                self.current_user = user
                self._enroll_fingerprint()
                self.current_user = None

        except Exception as e:
            print(f"Registration failed: {e}")

    def _enroll_fingerprint(self) -> None:
        """Enroll fingerprint for current user."""
        if not self.current_user:
            print("Error: Must be logged in to enroll fingerprint")
            return

        if not self.fp_device:
            print("Error: Fingerprint device not available")
            return

        print("\n--- Fingerprint Enrollment ---")
        print("You will need to scan your finger 3 times")

        try:
            self.fp_device.open_device()
            self.fp_device.init_database()

            try:
                template = self.fp_device.enroll()

                # Save to database
                success = self.db.update_user_fingerprint(
                    self.current_user.id, template
                )
                if success:
                    print("\nFingerprint enrolled successfully!")
                    self.current_user.fingerprint_template = template
                else:
                    print("Error: Failed to save fingerprint")
            finally:
                self.fp_device.close_database()
                self.fp_device.close_device()

        except (DeviceError, CaptureTimeoutError) as e:
            print(f"Enrollment failed: {e}")

    def _view_profile(self) -> None:
        """View current user profile."""
        if not self.current_user:
            return

        print("\n--- Profile ---")
        print(f"Username: {self.current_user.username}")
        print(f"Status: {'Active' if self.current_user.is_active else 'Disabled'}")
        print(
            f"Fingerprint enrolled: {'Yes' if self.current_user.fingerprint_template else 'No'}"
        )
        print(f"Created: {self.current_user.created_at}")

    def _logout(self) -> None:
        """Logout current user."""
        if self.current_user:
            print(f"\nGoodbye, {self.current_user.username}!")
            self.current_user = None

    def _admin_panel(self) -> None:
        """Admin management panel."""
        print("\n--- Admin Panel ---")
        print("Warning: This is a simplified admin panel")
        print("In production, this should require admin authentication\n")

        print("1. List all users")
        print("2. Unlock user account")
        print("3. Disable user account")
        print("4. Enable user account")
        print("5. Back to main menu")

        choice = input("\nSelect option: ").strip()

        if choice == "1":
            self._list_users()
        elif choice == "2":
            self._unlock_user()
        elif choice == "3":
            self._disable_user()
        elif choice == "4":
            self._enable_user()
        elif choice == "5":
            return
        else:
            print("Invalid option")

    def _list_users(self) -> None:
        """List all users."""
        users = self.db.get_all_users()

        print("\n--- User List ---")
        print(f"{'ID':<5} {'Username':<20} {'Status':<10} {'Fingerprint':<12}")
        print("-" * 50)

        for user in users:
            status = "Active" if user.is_active else "Disabled"
            fp_status = "Yes" if user.fingerprint_template else "No"
            print(f"{user.id:<5} {user.username:<20} {status:<10} {fp_status:<12}")

    def _unlock_user(self) -> None:
        """Unlock a user account."""
        username = input("Username to unlock: ").strip()
        user = self.db.get_user_by_username(username)

        if not user:
            print("User not found")
            return

        if self.auth.unlock_account(user.id):
            print(f"User '{username}' has been unlocked")
        else:
            print(f"User '{username}' was not locked")

    def _disable_user(self) -> None:
        """Disable a user account."""
        username = input("Username to disable: ").strip()
        user = self.db.get_user_by_username(username)

        if not user:
            print("User not found")
            return

        if self.db.disable_user(user.id):
            print(f"User '{username}' has been disabled")
        else:
            print("Failed to disable user")

    def _enable_user(self) -> None:
        """Enable a user account."""
        username = input("Username to enable: ").strip()
        user = self.db.get_user_by_username(username)

        if not user:
            print("User not found")
            return

        if self.db.enable_user(user.id):
            print(f"User '{username}' has been enabled")
        else:
            print("Failed to enable user")

    def cleanup(self) -> None:
        """Clean up resources."""
        if self.fp_device:
            self.fp_device.cleanup()


def main():
    """Entry point for CLI."""
    cli = LoginCLI()
    cli.run()


if __name__ == "__main__":
    main()
