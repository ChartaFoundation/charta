#!/bin/bash
# Setup CRON job for automated AGA smart crawls

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
CRON_SCRIPT="$SCRIPT_DIR/run_smart_crawl.sh"

# Make sure the script is executable
chmod +x "$CRON_SCRIPT"

# Create CRON entry
# Weekly smart crawl check: Every Monday at 2:00 AM
CRON_ENTRY="0 2 * * 1 $CRON_SCRIPT --check-only >> $PROJECT_DIR/logs/cron_smart_crawl.log 2>&1"

# Check if CRON entry already exists
if crontab -l 2>/dev/null | grep -q "$CRON_SCRIPT"; then
    echo "CRON entry already exists. Current crontab:"
    crontab -l | grep "$CRON_SCRIPT"
    echo ""
    read -p "Do you want to replace it? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        # Remove existing entry
        crontab -l 2>/dev/null | grep -v "$CRON_SCRIPT" | crontab -
        # Add new entry
        (crontab -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -
        echo "✓ CRON entry updated"
    else
        echo "Keeping existing CRON entry"
    fi
else
    # Add new CRON entry
    (crontab -l 2>/dev/null; echo "$CRON_ENTRY") | crontab -
    echo "✓ CRON entry added"
fi

# Create logs directory if it doesn't exist
mkdir -p "$PROJECT_DIR/logs"

echo ""
echo "Current CRON jobs:"
crontab -l | grep -E "(smart_crawl|run_smart_crawl)" || echo "  (none found)"
echo ""
echo "To view all CRON jobs: crontab -l"
echo "To remove CRON job: crontab -e (then delete the line)"
echo ""
echo "CRON schedule: Every Monday at 2:00 AM"
echo "Log file: $PROJECT_DIR/logs/cron_smart_crawl.log"
