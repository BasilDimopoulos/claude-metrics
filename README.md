# Claude Metrics — Automated Marketing Reporting

Autonomous marketing analytics powered by Claude Code. Fetches Meta Ads performance data daily, stores structured historical snapshots, and generates markdown reports with comparisons and red flag alerts — all in a self-maintaining wiki you browse in Obsidian.

---

## How it works

1. A macOS `launchd` job runs every morning at 08:00.
2. It fetches the previous day's Meta Ads data via the Meta Ads CLI.
3. A Claude Code agent reads the wiki, stores a structured snapshot per campaign, computes day-over-day and 7-day-average comparisons, evaluates red flag rules, and writes a markdown report.
4. Reports appear in Obsidian under `wiki/clients/<client>/reports/daily/`.

---

## Prerequisites

- macOS (launchd scheduling)
- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/) (recommended) or pip
- [Claude Code CLI](https://claude.ai/code) — authenticated and on your PATH
- A Meta system user access token with the following scopes:
  - `business_management`
  - `ads_management`
  - `read_insights`
  - `pages_show_list`
- Your Meta Ad Account ID and Business ID

---

## Setup

### 1. Clone the repo

```bash
git clone <repo-url>
cd claude_metrics
```

### 2. Install the Meta Ads CLI

```bash
cd meta_cli

# With uv (recommended):
uv sync

# Or with pip:
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

### 3. Configure credentials

```bash
cp .env.example .env   # if .env.example exists, otherwise create .env manually
```

Edit `meta_cli/.env` and fill in your credentials:

```dotenv
ACCESS_TOKEN="your_meta_system_user_access_token"
AD_ACCOUNT_ID="your_ad_account_id"          # with or without the act_ prefix
BUSINESS_ID="your_business_id"              # optional
```

**Never commit `.env`.** It is listed in `.gitignore`.

### 4. Verify the connection

```bash
cd meta_cli

# Confirm the CLI can see your token:
.venv/bin/meta auth status

# Confirm which ad account is configured:
.venv/bin/meta ads adaccount current

# List active campaigns (quick sanity check):
.venv/bin/meta --output json ads campaign list --limit 10
```

### 5. Run a manual data fetch

```bash
# Fetch yesterday's full-day data:
scripts/run_last_7d_report.sh

# Check the output:
cat reports/historical/last_7d/active_adsets.csv
```

### 6. Set up the automated daily job

```bash
cd ..   # back to repo root

# Copy the launchd plist to LaunchAgents:
cp meta_cli/launchd/com.sabic.daily-report.plist \
   ~/Library/LaunchAgents/

# Register the job (survives reboots):
launchctl load ~/Library/LaunchAgents/com.sabic.daily-report.plist

# Confirm it loaded:
launchctl list | grep sabic
```

The job runs every morning at **08:00 local time**. To change the time, edit `meta_cli/launchd/com.sabic.daily-report.plist` (update `Hour` and `Minute`), then reload:

```bash
launchctl unload ~/Library/LaunchAgents/com.sabic.daily-report.plist
cp meta_cli/launchd/com.sabic.daily-report.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.sabic.daily-report.plist
```

### 7. Run the first report manually

The first run will detect missing history, automatically backfill the last 7 days, then generate today's report:

```bash
launchctl start com.sabic.daily-report

# Watch progress:
tail -f meta_cli/logs/daily-report.log
```

---

## Where to find reports

| Output | Path |
|--------|------|
| Daily report (markdown) | `wiki/clients/sabic/reports/daily/YYYY-MM-DD.md` |
| Historical snapshots | `wiki/clients/sabic/ads-analytics/campaigns/<slug>/YYYY-MM-DD.md` |
| Pipeline log | `meta_cli/logs/daily-report.log` |
| Raw CSV/JSON (not committed) | `meta_cli/reports/daily/yesterday/` |

Open the vault in [Obsidian](https://obsidian.md) and browse the wiki with full graph view and wikilink navigation.

---

## Running scripts manually

All scripts live in `meta_cli/scripts/`.

| Script | What it does |
|--------|-------------|
| `run_today_report.sh` | Fetch today's partial-day metrics → `reports/daily/today/` |
| `run_last_7d_report.sh` | Fetch the last 7 full days → `reports/historical/last_7d/` |
| `run_daily_report.sh` | Full pipeline: backfill check → fetch yesterday → store snapshots → generate report |
| `backfill_history.sh` | Fetch and store D-7 to D-1 snapshots (run once on first setup if needed) |

---

## Troubleshooting

**Auth failure**
```bash
cd meta_cli && .venv/bin/meta auth status
```
Check that `ACCESS_TOKEN` in `.env` is a valid, non-expired system user token.

**`claude: command not found` in launchd**
Find where Claude Code is installed:
```bash
which claude
```
Add that directory to the `PATH` key in `meta_cli/launchd/com.sabic.daily-report.plist` and reload the job.

**Report not generated / "pending approval" in log**
The Claude agent needs pre-approved tool access. Confirm `run_daily_report.sh` includes:
```bash
claude --print --allowedTools "Read,Write,Edit,Bash" -p "..."
```

**Rate limit hit**
Claude Code usage resets on a daily cycle. The pipeline will succeed on the next run. Historical data is already stored — nothing is lost.

**Job not running at scheduled time**
The machine must be on and awake at 08:00. The job does not run on wake if the scheduled time was missed (`RunAtLoad false`). Trigger manually with:
```bash
launchctl start com.sabic.daily-report
```

**Check launchd errors directly:**
```bash
cat meta_cli/logs/launchd-error.log
launchctl list com.sabic.daily-report
```

---

## Adding a new client

See `wiki/clients/_template/profile.md` for the client page template and `CLAUDE.md` for the `ADD_CLIENT` operation. Once the profile is created, update `run_daily_report.sh` to include the new client's slug in the history check and report prompt.

---

## Project structure

```
claude_metrics/
├── CLAUDE.md                         ← wiki schema and agent rules
├── index.md                          ← content catalog
├── log.md                            ← operation log
├── meta_cli/
│   ├── .env                          ← credentials (not committed)
│   ├── scripts/
│   │   ├── run_daily_report.sh       ← main daily pipeline
│   │   ├── backfill_history.sh       ← one-time history bootstrap
│   │   ├── run_today_report.sh
│   │   └── run_last_7d_report.sh
│   ├── launchd/
│   │   └── com.sabic.daily-report.plist
│   ├── logs/                         ← pipeline logs (not committed)
│   └── reports/                      ← raw JSON/CSV output (not committed)
└── wiki/
    ├── overview.md
    ├── clients/
    │   └── sabic/
    │       ├── profile.md
    │       ├── ads-analytics/campaigns/<slug>/YYYY-MM-DD.md
    │       └── reports/daily/YYYY-MM-DD.md
    ├── tools/
    ├── processes/
    └── concepts/
```
