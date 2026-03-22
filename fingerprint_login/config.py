"""Configuration constants for the fingerprint login system."""

# Authentication settings
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30
MIN_PASSWORD_LENGTH = 8

# Fingerprint settings
FINGERPRINT_CAPTURE_TIMEOUT = 30  # seconds
FINGERPRINT_DEVICE_INDEX = 0
FINGERPRINT_TEMPLATE_SIZE = 2048
FINGERPRINT_IMAGE_WIDTH = 300
FINGERPRINT_IMAGE_HEIGHT = 400

# Database settings
DATABASE_PATH = "auth_system.db"

# Security settings
BCRYPT_ROUNDS = 12
SESSION_TIMEOUT_MINUTES = 30

# SDK Library path
SDK_LIBRARY_PATH = "/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs/libzkfp.so"
