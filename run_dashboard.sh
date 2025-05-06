#!/bin/bash
# ScrollChain Terminal Dashboard Launcher

# Make script executable if it isn't already
chmod +x cli/scrollchain_cli.py

# Check if python is available
if command -v python3 &>/dev/null; then
    python3 cli/scrollchain_cli.py dashboard
elif command -v python &>/dev/null; then
    python cli/scrollchain_cli.py dashboard
else
    echo "Python interpreter not found. Please install Python to run the dashboard."
    exit 1
fi