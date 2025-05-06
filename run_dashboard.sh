#!/bin/bash

# ScrollChain Terminal Dashboard Runner
# This script runs the ScrollChain CLI Dashboard

echo "Starting ScrollChain Terminal Dashboard..."
echo

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed."
    exit 1
fi

# Check if required packages are installed
echo "Checking dependencies..."
python3 -c "import tabulate, requests" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Installing required packages..."
    pip install tabulate requests
fi

# Create data directory if it doesn't exist
mkdir -p data

# Run the dashboard
echo "Launching dashboard..."
echo "--------------------------------------------"
python3 cli/dashboard.py $@

# Exit with the dashboard's exit code
exit $?