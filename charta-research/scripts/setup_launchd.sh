#!/bin/bash
# Setup launchd (macOS) service for automated AGA smart crawls

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
PLIST_FILE="$SCRIPT_DIR/com.dta.aga.smartcrawl.plist"
LAUNCHD_DIR="$HOME/Library/LaunchAgents"
PLIST_NAME="com.dta.aga.smartcrawl.plist"
TARGET_PLIST="$LAUNCHD_DIR/$PLIST_NAME"

# Update plist with actual project path
sed -i.bak "s|/Users/dalerogers/Projects/active/experimental/charta/charta-research|$PROJECT_DIR|g" "$PLIST_FILE"
rm -f "$PLIST_FILE.bak"

# Create LaunchAgents directory if it doesn't exist
mkdir -p "$LAUNCHD_DIR"

# Copy plist to LaunchAgents
cp "$PLIST_FILE" "$TARGET_PLIST"

# Create logs directory
mkdir -p "$PROJECT_DIR/logs"

# Check if service is already loaded
if launchctl list | grep -q "com.dta.aga.smartcrawl"; then
    echo "Service already loaded. Unloading first..."
    launchctl unload "$TARGET_PLIST" 2>/dev/null || true
fi

# Load the service
launchctl load "$TARGET_PLIST"

echo "✓ launchd service installed and loaded"
echo ""
echo "Service name: com.dta.aga.smartcrawl"
echo "Schedule: Every Monday at 2:00 AM"
echo "Log file: $PROJECT_DIR/logs/launchd_smart_crawl.log"
echo ""
echo "To check status: launchctl list | grep smartcrawl"
echo "To unload: launchctl unload $TARGET_PLIST"
echo "To reload: launchctl unload $TARGET_PLIST && launchctl load $TARGET_PLIST"
