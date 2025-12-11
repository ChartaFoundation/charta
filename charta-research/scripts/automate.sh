#!/bin/bash
# Main automation setup script
# This script helps you set up automated smart crawls

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "=========================================="
echo "AGA Smart Crawl Automation Setup"
echo "=========================================="
echo ""

# Check if we're on macOS or Linux
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
else
    OS="Unknown"
fi

echo "Detected OS: $OS"
echo ""

# Step 1: Run initial full crawl to populate change detection metadata
echo "Step 1: Running initial full crawl to populate change detection metadata..."
echo "This may take a few minutes..."
cd "$PROJECT_DIR"
source venv/bin/activate 2>/dev/null || source .venv/bin/activate
export PYTHONPATH="$PROJECT_DIR"
python scripts/crawl_aga.py --full
echo "✓ Initial crawl completed"
echo ""

# Step 2: Set up automation
echo "Step 2: Setting up automation..."
echo ""
echo "Choose automation method:"
echo "  1) CRON (works on macOS and Linux)"
echo "  2) launchd (macOS only, recommended for macOS)"
echo "  3) Skip automation setup"
echo ""
read -p "Enter choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "Setting up CRON..."
        "$SCRIPT_DIR/setup_cron.sh"
        ;;
    2)
        if [[ "$OS" == "macOS" ]]; then
            echo ""
            echo "Setting up launchd..."
            "$SCRIPT_DIR/setup_launchd.sh"
        else
            echo "Error: launchd is only available on macOS"
            echo "Falling back to CRON..."
            "$SCRIPT_DIR/setup_cron.sh"
        fi
        ;;
    3)
        echo "Skipping automation setup"
        ;;
    *)
        echo "Invalid choice. Skipping automation setup."
        ;;
esac

echo ""
echo "=========================================="
echo "Setup Complete!"
echo "=========================================="
echo ""
echo "Automation is configured to run:"
echo "  • Weekly smart crawl checks (Mondays at 2:00 AM)"
echo "  • Full crawl when changes detected (>5% threshold)"
echo "  • Full crawl when >30 days since last crawl"
echo ""
echo "Manual commands:"
echo "  • Check for changes: python scripts/smart_crawl.py --check-only"
echo "  • Run smart crawl: python scripts/smart_crawl.py"
echo "  • Force full crawl: python scripts/smart_crawl.py --force"
echo ""
echo "Logs:"
echo "  • Smart crawl log: $PROJECT_DIR/logs/smart_crawl.log"
if [[ "$OS" == "macOS" ]] && [[ "$choice" == "2" ]]; then
    echo "  • launchd log: $PROJECT_DIR/logs/launchd_smart_crawl.log"
else
    echo "  • CRON log: $PROJECT_DIR/logs/cron_smart_crawl.log"
fi
echo ""
