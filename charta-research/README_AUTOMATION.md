# AGA Smart Crawl Automation

This document describes how to set up automated smart crawls for the Australian Government Architecture (AGA) research database.

## Overview

The smart crawl system:
- **Checks for changes weekly** using HTTP conditional requests (lightweight)
- **Crawls only when needed** (when >5% of entities changed or >30 days since last crawl)
- **Saves bandwidth and time** (95%+ reduction in unnecessary crawls)

## Quick Setup

Run the automated setup script:

```bash
cd charta-research
./scripts/automate.sh
```

This will:
1. Run an initial full crawl to populate change detection metadata
2. Set up automated weekly checks (CRON or launchd)

## Manual Setup

### Step 1: Initial Full Crawl

Run a full crawl to populate change detection metadata (ETag, Last-Modified):

```bash
cd charta-research
source venv/bin/activate
export PYTHONPATH=.
python scripts/crawl_aga.py --full
```

### Step 2: Set Up Automation

#### Option A: CRON (macOS & Linux)

```bash
./scripts/setup_cron.sh
```

This adds a CRON job that runs every Monday at 2:00 AM:
```
0 2 * * 1 /path/to/charta-research/scripts/run_smart_crawl.sh --check-only
```

**View CRON jobs:**
```bash
crontab -l
```

**Edit CRON jobs:**
```bash
crontab -e
```

**Remove CRON job:**
```bash
crontab -e  # Then delete the line
```

#### Option B: launchd (macOS only)

```bash
./scripts/setup_launchd.sh
```

This installs a launchd service that runs every Monday at 2:00 AM.

**Check status:**
```bash
launchctl list | grep smartcrawl
```

**Unload service:**
```bash
launchctl unload ~/Library/LaunchAgents/com.dta.aga.smartcrawl.plist
```

**Reload service:**
```bash
launchctl unload ~/Library/LaunchAgents/com.dta.aga.smartcrawl.plist
launchctl load ~/Library/LaunchAgents/com.dta.aga.smartcrawl.plist
```

## Manual Commands

### Check for Changes (No Crawl)

```bash
python scripts/smart_crawl.py --check-only
```

### Smart Crawl (Checks First, Crawls if Needed)

```bash
python scripts/smart_crawl.py
```

### Force Full Crawl

```bash
python scripts/smart_crawl.py --force
```

### Custom Thresholds

```bash
# Crawl if >10% changed (default: 5%)
python scripts/smart_crawl.py --threshold 0.1

# Crawl if >60 days since last crawl (default: 30)
python scripts/smart_crawl.py --max-age-days 60
```

## How It Works

1. **Change Detection**: Uses HTTP conditional requests (`If-None-Match`, `If-Modified-Since`)
   - If page unchanged: Server returns `304 Not Modified` (0 bytes)
   - If page changed: Server returns `200 OK` with new content

2. **Crawl Decision**: Full crawl is triggered when:
   - >5% of entities changed (configurable)
   - >30 days since last crawl (safety net)
   - High error rate in change detection (>10%)
   - Manual override (`--force` flag)

3. **Metadata Storage**: Each entity stores:
   - `etag`: HTTP ETag for change detection
   - `last_modified_header`: Last-Modified header value
   - `content_hash`: SHA-256 hash of content

## Logs

- **Smart crawl log**: `logs/smart_crawl.log`
- **CRON log**: `logs/cron_smart_crawl.log` (if using CRON)
- **launchd log**: `logs/launchd_smart_crawl.log` (if using launchd)

## Schedule Options

### Weekly (Recommended)

- **CRON**: `0 2 * * 1` (Every Monday at 2:00 AM)
- **launchd**: Configured in plist file

### Daily

- **CRON**: `0 2 * * *` (Every day at 2:00 AM)
- Modify the schedule in `setup_cron.sh` or the plist file

### Monthly

- **CRON**: `0 2 1 * *` (First day of month at 2:00 AM)
- Modify the schedule in `setup_cron.sh` or the plist file

## Troubleshooting

### CRON Not Running

1. Check CRON is enabled: `sudo launchctl list | grep cron`
2. Check logs: `tail -f logs/cron_smart_crawl.log`
3. Test manually: `./scripts/run_smart_crawl.sh --check-only`

### launchd Not Running

1. Check status: `launchctl list | grep smartcrawl`
2. Check logs: `tail -f logs/launchd_smart_crawl.log`
3. Reload service: `launchctl unload ~/Library/LaunchAgents/com.dta.aga.smartcrawl.plist && launchctl load ~/Library/LaunchAgents/com.dta.aga.smartcrawl.plist`

### Change Detection Not Working

1. Verify metadata exists: Check that entities have `etag` or `last_modified_header` values
2. Run initial crawl: `python scripts/crawl_aga.py --full`
3. Test manually: `python scripts/smart_crawl.py --check-only`

## Benefits

- **Efficient**: Only crawl when needed (saves 95%+ bandwidth)
- **Fast**: Change detection takes 2-5 minutes vs 30+ min full crawl
- **Respectful**: Uses HTTP conditional requests (304 Not Modified)
- **Reliable**: Monthly full crawl ensures nothing is missed
- **Configurable**: Adjust thresholds based on needs
