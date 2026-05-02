---
title: Daily Report — Scheduler Setup
type: process
tags: [setup, launchd, scheduling]
created: 2026-05-02
updated: 2026-05-02
---

# Process: Daily Report — Scheduler Setup

**Run once** to install the macOS launchd job that triggers the daily report automatically.
**Platforms involved:** macOS (launchd)

---

## Overview

The daily report is triggered by a macOS launchd agent that runs `run_daily_report.sh` at a scheduled time each day. The plist is pre-configured and just needs to be installed.

Files:
| File | Purpose |
|------|---------|
| `meta_cli/scripts/run_daily_report.sh` | Main pipeline: fetches data → runs Claude agent → writes report |
| `meta_cli/launchd/com.sabic.daily-report.plist` | launchd job definition |
| `meta_cli/logs/daily-report.log` | Pipeline log (appended each run) |
| `meta_cli/logs/launchd.log` | launchd stdout capture |
| `meta_cli/logs/launchd-error.log` | launchd stderr capture |

---

## Install

```bash
# 1. Copy plist to LaunchAgents
cp /Users/basildimopoulos/dev/claude_metrics/meta_cli/launchd/com.sabic.daily-report.plist \
   ~/Library/LaunchAgents/

# 2. Load the job (registers it with launchd — survives reboots)
launchctl load ~/Library/LaunchAgents/com.sabic.daily-report.plist
```

The job is now registered. It will run at 08:00 every morning.

---

## Verify Installation

```bash
# Confirm it's loaded
launchctl list | grep sabic

# Expected output (PID will be - if not currently running):
# -   0   com.sabic.daily-report
```

---

## Run Manually (test)

```bash
# Run now without waiting for the scheduled time
launchctl start com.sabic.daily-report

# Or run the script directly (useful for debugging):
/Users/basildimopoulos/dev/claude_metrics/meta_cli/scripts/run_daily_report.sh
```

---

## Change the Schedule

Edit the plist at `meta_cli/launchd/com.sabic.daily-report.plist`:

```xml
<key>StartCalendarInterval</key>
<dict>
    <key>Hour</key>
    <integer>8</integer>   <!-- Change this -->
    <key>Minute</key>
    <integer>0</integer>   <!-- And this -->
</dict>
```

After editing:
```bash
# Reload to apply changes
launchctl unload ~/Library/LaunchAgents/com.sabic.daily-report.plist
cp meta_cli/launchd/com.sabic.daily-report.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.sabic.daily-report.plist
```

---

## Uninstall

```bash
launchctl unload ~/Library/LaunchAgents/com.sabic.daily-report.plist
rm ~/Library/LaunchAgents/com.sabic.daily-report.plist
```

---

## Troubleshoot

**Job not running:**
```bash
# Check launchctl status
launchctl list com.sabic.daily-report

# Check for errors
cat /Users/basildimopoulos/dev/claude_metrics/meta_cli/logs/launchd-error.log
cat /Users/basildimopoulos/dev/claude_metrics/meta_cli/logs/daily-report.log
```

**Auth failure:** Run `.venv/bin/meta auth status` inside `meta_cli/` to confirm the token is valid.

**Writes blocked / "pending approval" in log:** The script uses `--allowedTools "Read,Write,Edit,Bash"` to pre-approve file operations. If you see approval prompts in the log, confirm this flag is present in `run_daily_report.sh`.

**Claude not found:** Ensure `claude` is on the PATH used by launchd. The plist includes `/Users/basildimopoulos/.local/bin` (where `claude` lives), `/opt/homebrew/bin`, and `/usr/local/bin`. If `claude` moves:
```bash
which claude   # find the path
```
Then add that directory to the `PATH` key in the plist's `EnvironmentVariables` dict.

**Machine was off at 08:00:** The job will NOT auto-run on wake (`RunAtLoad` is false). Run it manually with `launchctl start com.sabic.daily-report` or wait until the next morning.

---

## Notes
- The plist at `meta_cli/launchd/` is the source of truth. The copy in `~/Library/LaunchAgents/` is what launchd reads. Keep them in sync.
- If you move the repo, update the paths in the plist and re-install.
