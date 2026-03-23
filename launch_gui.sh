#!/bin/bash
# Launcher script for fingerprint login GUI

# Set library path for fingerprint SDK
export LD_LIBRARY_PATH=/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs:$LD_LIBRARY_PATH

# Change to the code directory
cd /home/schuyler/code

# Run the GUI application
python3 -m fingerprint_login.gui.run_gui
