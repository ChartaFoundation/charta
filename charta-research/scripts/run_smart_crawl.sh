#!/bin/bash
# Wrapper script for smart crawl automation
# This script can be called by CRON or other schedulers

set -e

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

# Change to project directory
cd "$PROJECT_DIR"

# Activate virtual environment
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
elif [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
else
    echo "Error: Virtual environment not found" >&2
    exit 1
fi

# Set PYTHONPATH
export PYTHONPATH="$PROJECT_DIR"

# Run smart crawl
# Use --check-only for weekly checks, remove for full smart crawl
python scripts/smart_crawl.py "$@"

# Exit with the exit code from the Python script
exit $?
