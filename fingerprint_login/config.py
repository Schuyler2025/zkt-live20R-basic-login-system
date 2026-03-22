"""Configuration constants for the fingerprint login system."""

import os

# Authentication settings
MAX_LOGIN_ATTEMPTS: int = 5
LOCKOUT_DURATION_MINUTES: int = 30
MIN_PASSWORD_LENGTH: int = 8

# Fingerprint settings
FINGERPRINT_CAPTURE_TIMEOUT: int = 30  # seconds
FINGERPRINT_DEVICE_INDEX: int = 0
FINGERPRINT_TEMPLATE_SIZE: int = 2048
FINGERPRINT_IMAGE_WIDTH: int = 300
FINGERPRINT_IMAGE_HEIGHT: int = 400

# Database settings
DATABASE_PATH: str = os.getenv("AUTH_DB_PATH", "auth_system.db")

# Security settings
BCRYPT_ROUNDS: int = 12
SESSION_TIMEOUT_MINUTES: int = 30

# SDK Library path
SDK_LIBRARY_PATH: str = os.getenv(
    "ZKFP_SDK_PATH",
    "/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs/libzkfp.so",
)
