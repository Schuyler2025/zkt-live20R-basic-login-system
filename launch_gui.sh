#!/bin/bash
# Launcher script for fingerprint login GUI

set -e

# Set library path for fingerprint SDK
export LD_LIBRARY_PATH=/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs:$LD_LIBRARY_PATH

# Reconstruct the invoking user's desktop session when launched via sudo.
# Without XDG_RUNTIME_DIR, Qt cannot connect to Wayland.
if [ -n "${SUDO_UID:-}" ] && [ -z "${XDG_RUNTIME_DIR:-}" ]; then
    export XDG_RUNTIME_DIR="/run/user/$SUDO_UID"
fi

if [ -z "${WAYLAND_DISPLAY:-}" ] && [ -n "${XDG_RUNTIME_DIR:-}" ]; then
    if [ -S "$XDG_RUNTIME_DIR/wayland-0" ]; then
        export WAYLAND_DISPLAY="wayland-0"
    fi
fi

# Choose the Qt platform dynamically instead of forcing Wayland unconditionally.
if [ -n "${XDG_RUNTIME_DIR:-}" ] && [ -n "${WAYLAND_DISPLAY:-}" ] && [ -S "$XDG_RUNTIME_DIR/$WAYLAND_DISPLAY" ]; then
    export QT_QPA_PLATFORM=wayland
elif [ -n "${DISPLAY:-}" ]; then
    export QT_QPA_PLATFORM=xcb
else
    unset QT_QPA_PLATFORM
fi

# Change to the code directory
cd /home/schuyler/code

# Prefer the project's virtualenv so GUI dependencies like PyQt5 are found
PYTHON_BIN="/home/schuyler/code/venv/bin/python"
if [ ! -x "$PYTHON_BIN" ]; then
    echo "Missing virtualenv Python at $PYTHON_BIN" >&2
    echo "Install dependencies first: python3 -m venv venv && ./venv/bin/pip install -r requirements.txt" >&2
    exit 1
fi

# Run the GUI application
"$PYTHON_BIN" -m fingerprint_login.gui.run_gui
