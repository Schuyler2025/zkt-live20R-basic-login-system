#!/bin/bash
# Launcher script for fingerprint login system

export LD_LIBRARY_PATH=/home/schuyler/code/ZKFingerSDK-For-Linux_20251203/libs:$LD_LIBRARY_PATH

# Change to the code directory
cd /home/schuyler/code

# Run the application
python3 run.py
