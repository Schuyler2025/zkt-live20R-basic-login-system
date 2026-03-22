#!/usr/bin/env python3
"""Launcher script for fingerprint login system."""

import sys
import os

# Add the parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fingerprint_login.main import main

if __name__ == "__main__":
    main()
