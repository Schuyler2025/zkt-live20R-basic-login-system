#!/bin/bash
# Launcher script for fingerprint login system

set -e

export LD_LIBRARY_PATH=/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs:$LD_LIBRARY_PATH

# Change to the code directory
cd /home/schuyler/code

# Prefer the project's virtualenv so CLI dependencies like bcrypt are found
PYTHON_BIN="/home/schuyler/code/venv/bin/python"
if [ ! -x "$PYTHON_BIN" ]; then
    echo "Missing virtualenv Python at $PYTHON_BIN" >&2
    echo "Install dependencies first: python3 -m venv venv && ./venv/bin/pip install -r requirements.txt" >&2
    exit 1
fi

# Run the application
"$PYTHON_BIN" run.py
