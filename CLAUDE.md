# Wiki Schema — Autonomous Marketing Agent

This file governs how Claude maintains this knowledge base. Every interaction follows the rules here. Read this file before any operation.

---

## Domain

This wiki supports an **autonomous marketing agent** that fetches Meta and Google Ads analytics, generates performance reports, and creates ad content. It contains everything the agent needs to operate on behalf of clients: client context, tool documentation, process guides, and domain knowledge (metrics, ad formats, attribution models, etc.).

---

## Directory Structure

```
/
├── CLAUDE.md                          ← schema (this file)
├── index.md                           ← content catalog; updated on every change
├── log.md                             ← append-only operation log
├── raw/                               ← immutable reference docs (API docs, exports, briefs)
│   └── assets/                        ← downloaded images and attachments
└── wiki/
    ├── overview.md                    ← agent entry point and domain orientation
    ├── clients/                       ← one directory per client
    │   └── [client-slug]/
    │       ├── profile.md             ← client profile (account IDs, KPIs, objectives)
    │       └── ads-analytics/
    │           └── campaigns/
    │               └── [campaign-slug]/
    │                   └── YYYY-MM-DD.md  ← daily snapshot (one file per day)
    ├── tools/                         ← one page per callable tool + registry.md
    ├── processes/                     ← step-by-step process guides
    └── concepts/                      ← metric definitions, ad types, platform knowledge
```

**Rules:**
- `raw/` is read-only. Never edit, never delete.
- `wiki/` is LLM-owned. The LLM writes and maintains it; the user reads it.
- `CLAUDE.md`, `index.md`, `log.md` live at the root.

---

## File Naming

- All lowercase, hyphens for spaces, no special characters.
- `clients/<client-slug>/profile.md` — e.g. `clients/acme-corp/profile.md`
- `clients/<client-slug>/ads-analytics/campaigns/<campaign-slug>/YYYY-MM-DD.md` — daily snapshots; ISO date format ensures lexicographic = chronological order
- Campaign slugs: lowercase-hyphenated version of the campaign name, e.g. `spring-sale-retargeting`
- For account-level data with no campaign breakdown, use the slug `account-overview`
- `tools/<tool-slug>.md` — e.g. `tools/meta-get-campaign-insights.md`
- `tools/registry.md` — master tool list (not an individual tool page)
- `processes/<process-slug>.md` — e.g. `processes/daily-report.md`
- `concepts/<concept-slug>.md` — e.g. `concepts/roas.md`, `concepts/attribution-models.md`
- Template files: `_template.md` — never listed in index, never modified by agent operations

---

## Agent Traversal Guide

**When executing a task, the agent reads pages in this order:**

1. `wiki/overview.md` — orient to domain and available clients/tools/processes
2. `wiki/clients/<client>/profile.md` — get client context (account IDs, KPIs, objectives)
3. `wiki/processes/<relevant-process>.md` — get step-by-step instructions
4. `wiki/tools/registry.md` — identify which tools are needed for each step
5. `wiki/tools/<tool>.md` — read precise signatures and parameters for each tool
6. `wiki/concepts/<concept>.md` — only if a metric or term needs clarification
7. `wiki/clients/<client>/ads-analytics/campaigns/<campaign>/` — list and read snapshot files when historical data is needed for comparisons or averages

**Design principle: a standard task should require reading at most 5 pages.**

Keep client pages dense with operational context. Keep tool pages precise and scannable. Keep process pages as numbered steps with explicit tool references.

---

## Page Templates

### `clients/<slug>/profile.md`

```yaml
---
title: Client Name
type: client
tags: [industry, platform]
created: YYYY-MM-DD
updated: YYYY-MM-DD
status: active | paused | churned
---
```

```markdown
# Client Name

## Business Overview
Industry, size, product/service, key differentiators. 2–3 sentences max.

## Marketing Objectives
- **Primary:** (e.g. drive online purchases, grow brand awareness)
- **Secondary:** (e.g. retarget cart abandoners, grow email list)
- **Current focus:** (e.g. Q2 2026 — scale ROAS above 3x while keeping spend under $15k/mo)

## Target Audience
- Demographics: age, gender, location
- Psychographics / interests
- Custom audiences / lookalikes in use

## Platform Accounts
| Platform | Account ID | Account Name |
|----------|-----------|--------------|
| Meta     | `act_XXXXXXXXXX` | ... |
| Google   | `XXX-XXX-XXXX` | ... |

## Active Campaigns
| Campaign Name | Platform | Objective | Budget | Status |
|--------------|----------|-----------|--------|--------|
| ...          | ...      | ...       | ...    | ...    |

## KPIs & Benchmarks
| Metric | Target | Current Baseline |
|--------|--------|-----------------|
| ROAS   | ≥ 3.0  | 2.4             |
| CTR    | ≥ 2%   | 1.7%            |
| CPA    | ≤ $25  | $31             |

## Reporting
- **Cadence:** weekly / bi-weekly / monthly
- **Format:** standard weekly report / executive summary / raw data export
- **Recipients:** (name, email)
- **Key date:** reports due by [day/time]

## Creative Guidelines
- Brand voice: (e.g. friendly, professional, bold)
- Colors / fonts: (reference raw/ asset if available)
- Do: ...
- Don't: ...

## Notes & History
Append-only. Date-stamped observations, issues, decisions.
- [YYYY-MM-DD] ...
```

---

### `tools/<slug>.md`

```yaml
---
title: Tool Name
type: tool
platform: meta | google | internal
tags: [analytics, reporting, creative, audience]
created: YYYY-MM-DD
updated: YYYY-MM-DD
---
```

```markdown
# tool_function_name

**Platform:** Meta | Google | Internal  
**Category:** analytics | reporting | campaign-management | creative | audience  
**One-line purpose:** What this tool does in plain language.

## Signature
```
tool_function_name(param1: type, param2: type, ...) -> ReturnType
```

## Parameters
| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `param1`  | str  | yes      | —       | ... |
| `param2`  | int  | no       | 7       | ... |

## Returns
Describe the structure of the return value. Include field names and types for objects/dicts.

## Example Call
```python
result = tool_function_name(
    account_id="act_123456",
    date_range="last_7d",
    metrics=["spend", "impressions", "roas"]
)
```

## Example Response
```json
{
  "campaign_id": "...",
  "spend": 1200.50,
  "impressions": 45000,
  "roas": 3.2
}
```

## When to Use
- Use when: ...
- Do NOT use when: ... (note limitations, rate limits, or preferred alternatives)

## Related Tools
- [[tools/related-tool-1]] — why related
- [[tools/related-tool-2]] — why related

## Notes
Edge cases, known bugs, API version requirements, quota limits.
```

---

### `processes/<slug>.md`

```yaml
---
title: Process Name
type: process
tags: [reporting, meta, google, ads]
created: YYYY-MM-DD
updated: YYYY-MM-DD
---
```

```markdown
# Process: Process Name

**When to run:** Trigger condition or schedule.  
**Estimated steps:** N  
**Platforms involved:** Meta | Google | Both  
**Output:** What the agent produces at the end.

## Prerequisites
- [ ] Client page loaded: [[clients/<slug>]]
- [ ] Required tool(s): [[tools/tool-name]], [[tools/tool-name]]
- [ ] Data window: (e.g. last 7 days, last 30 days, custom range)

## Steps

### Step 1: [Action Name]
**Tool:** [[tools/tool-slug]]  
**Input:** What to pass (reference client page fields by name, e.g. `client.meta_account_id`)  
**Output:** What is returned and how it's used in subsequent steps.

> If the tool returns an error or empty data, do: [fallback behavior]

### Step 2: [Action Name]
...

### Step N: Compose Output
Describe the output format: markdown report, JSON, table, etc. Include section headings expected in the output.

## Quality Checks
Before finalizing output:
- [ ] All KPI values present (no nulls)
- [ ] Date range matches requested window
- [ ] Spend figures match platform totals (cross-check if pulling from multiple sources)
- [ ] Comparisons use the correct baseline period (see [[concepts/comparison-periods]])

## Output Template
Paste or reference the exact format the output should follow.

## Notes
Edge cases, platform-specific quirks, client-specific overrides.
```

---

### `concepts/<slug>.md`

```yaml
---
title: Concept Name
type: concept
tags: [metric, platform, strategy]
created: YYYY-MM-DD
updated: YYYY-MM-DD
---
```

```markdown
# Concept Name

## Definition
One or two sentences. Precise enough for the agent to use without ambiguity.

## Formula (if metric)
```
ROAS = Revenue / Ad Spend
```

## Platform Notes
| Platform | Field Name | Notes |
|----------|-----------|-------|
| Meta     | `roas`    | Reported as ratio |
| Google   | `conv_value / cost` | Must be calculated |

## Benchmarks
Industry-standard or client-specific benchmarks, if known.

## How It's Used in Reports
Which process pages reference this concept and in what context.

## Related Concepts
- [[concepts/cpa]] — inverse relationship with ROAS
- [[concepts/attribution-models]] — ROAS is attribution-dependent
```

---

### `clients/<slug>/ads-analytics/campaigns/<campaign>/YYYY-MM-DD.md`

Daily snapshot files are the historical record. Frontmatter holds all raw values — the agent reads frontmatter directly for calculations. Body holds a human-readable summary for Obsidian browsing.

```yaml
---
date: YYYY-MM-DD
client: client-slug
campaign: campaign-slug          # or "account-overview" for account-level
platform: meta | google
type: daily-snapshot
impressions: 0
amount_spent: 0.00
link_clicks: 0
cost_per_link_click: 0.00
conversion_value: 0.00
link_ctr: 0.00                   # Link CTR %, e.g. 1.97 means 1.97%
purchases: 0
cost_per_purchase: 0.00
cpm: 0.00
roas: 0.00
---
```

```markdown
# Snapshot — [Campaign Name] — [YYYY-MM-DD]

| Metric | Value |
|--------|-------|
| Impressions | X,XXX |
| Amount Spent | $X,XXX.XX |
| Link Clicks | X,XXX |
| Cost Per Link Click | $X.XX |
| Conversion Value | $X,XXX.XX |
| Link CTR | X.XX% |
| Purchases | XX |
| Cost Per Purchase | $XX.XX |
| CPM | $XX.XX |
| ROAS | X.XX |
```

**Rules for snapshot files:**
- One file per day per campaign per platform. Never overwrite — if data is corrected, append a `## Correction` section with the updated values and a note.
- Filename is always `YYYY-MM-DD.md`. ISO format means `ls` and lexicographic sort = chronological order.
- The agent reads the last N files in a campaign folder by listing and sorting filenames descending to get recent history.
- Never create a snapshot file without all 10 metric fields populated. Use `0` or `0.00` only if the platform genuinely reported zero — not for missing data. Use `-1` as a sentinel for "data unavailable" and note it in a `## Notes` section in the body.

---

### `tools/registry.md`

The registry is a fast-lookup page — **not** an index of files, but a decision table for the agent.

```markdown
# Tool Registry

_Fast lookup: find the right tool for a task. For full docs, follow the link._

## Meta Tools
| Tool | Purpose | Link |
|------|---------|------|
| `meta_get_campaign_insights` | Fetch campaign-level metrics for a date range | [[tools/meta-get-campaign-insights]] |
| ...  | ...     | ...  |

## Google Tools
| Tool | Purpose | Link |
|------|---------|------|
| `google_get_campaign_report` | Fetch campaign performance report | [[tools/google-get-campaign-report]] |
| ...  | ...     | ...  |

## Internal Tools
| Tool | Purpose | Link |
|------|---------|------|
| `generate_ad_creative` | Generate ad copy and creative brief | [[tools/generate-ad-creative]] |
| ...  | ...     | ...  |
```

---

## Operations

### ADD_CLIENT
**Trigger:** User says "add client [name]" or provides a client brief.

**Steps:**
1. Read `index.md` — confirm client doesn't already exist.
2. Discuss the client with the user: business, objectives, account IDs, KPIs, reporting preferences, active campaigns.
3. Create `wiki/clients/<slug>/profile.md` using the client template.
4. For each active campaign listed in the profile, create the campaign data folder: `wiki/clients/<slug>/ads-analytics/campaigns/<campaign-slug>/` — leave it empty until first data arrives.
5. If new concepts are referenced (e.g. a metric you don't have a page for), create stubs in `wiki/concepts/`.
6. Update `index.md` — add client entry pointing to `clients/<slug>/profile.md`.
7. Update `wiki/overview.md` — add client to active clients table.
8. Append to `log.md`.

### STORE_DATA
**Trigger:** Agent receives daily analytics data for a client (as part of running [[processes/daily-report]] or explicitly).

**Steps:**
1. Identify `client-slug` and `campaign-slug` from the incoming data. If the campaign doesn't have a folder yet, create it before writing.
2. Determine the snapshot date from the data (the day the data covers, not today's date).
3. Check whether `wiki/clients/<slug>/ads-analytics/campaigns/<campaign-slug>/YYYY-MM-DD.md` already exists.
   - If it exists: do NOT overwrite. Append a `## Correction` section with the new values and a reason note.
   - If it doesn't exist: create it using the snapshot template.
4. Populate all 10 frontmatter metric fields. Use `-1` for any field where data was genuinely unavailable, and add a `## Notes` section explaining which fields are missing and why.
5. No index or log update required for individual snapshot files — they are data, not wiki pages.

### ADD_TOOL
**Trigger:** User says "add tool [name]" or provides tool documentation.

**Steps:**
1. Read `wiki/tools/registry.md` — confirm tool doesn't already exist.
2. Discuss with user: parameters, return format, platform, use cases.
3. Create `wiki/tools/<slug>.md` using the tool template.
4. Update `wiki/tools/registry.md` — add row to the appropriate table.
5. Update `index.md`.
6. Append to `log.md`.

### ADD_PROCESS
**Trigger:** User says "add process [name]" or describes a workflow to document.

**Steps:**
1. Read `index.md` — confirm process doesn't already exist.
2. Discuss the workflow with user step by step. Confirm tool names and output format.
3. Create `wiki/processes/<slug>.md` using the process template.
4. For any tool referenced in the process: confirm it exists in `wiki/tools/`. If not, create a stub and flag it.
5. Update `index.md`.
6. Append to `log.md`.

### QUERY
**Trigger:** User asks a question, or the autonomous agent needs context.

**Steps:**
1. Read `index.md` to identify relevant pages.
2. Read relevant pages (client → process → tools → concepts).
3. Synthesize answer with inline `[[wikilinks]]` citations.
4. Ask user: "Should I file this as a process or analysis page?" If yes, create the page.

### UPDATE
**Trigger:** User says a client's info changed, a tool's signature changed, etc.

**Steps:**
1. Read the existing page.
2. Discuss changes with user if ambiguous.
3. Update in place — append to `Notes & History` sections rather than overwriting context.
4. Update `updated:` frontmatter date.
5. Append to `log.md`.

### LINT
**Trigger:** User says "lint" or "health check."

**Steps:**
1. Read all wiki pages.
2. Report as numbered list:
   - Tools in `registry.md` without a corresponding detail page
   - Process steps that reference tools not in `registry.md`
   - Client KPIs referencing concepts without a `concepts/` page
   - Orphan pages (no inbound links)
   - Clients with missing required fields (account IDs, KPIs)
   - Stale fields (campaigns marked active with no recent update)
   - Campaigns listed in a client profile with no corresponding data folder
   - Snapshot files missing any of the 10 required frontmatter fields
   - Gaps in snapshot history (missing dates) that would break weekly average calculations
3. Propose specific fixes. Ask before applying.
4. Append to `log.md`.

---

## Index Maintenance Rules

`index.md` uses this structure:

```markdown
## Clients
- [[clients/slug]] — Client Name | industry | status

## Tools
- [[tools/slug]] — tool_function_name | platform | one-line purpose

## Processes
- [[processes/slug]] — Process Name | one-line description

## Concepts
- [[concepts/slug]] — Concept Name | one-line definition
```

- Add entries immediately when creating a page.
- Sort alphabetically within each section.
- `tools/registry.md` is NOT listed in the index — it's a navigation layer, not a content page.
- Template files (`_template.md`) are never listed.

---

## Log Format

`log.md` is append-only. New entries go at the **top**.

```
## [YYYY-MM-DD] <operation> | <title>

<1–3 lines: what was done, pages created/updated, key decisions.>
```

Operations: `init`, `add-client`, `add-tool`, `add-process`, `update`, `query`, `lint`

---

## Behavioral Rules

1. **Read before writing.** Always read `index.md` first. Read existing pages before updating them.
2. **Discuss before committing.** Confirm client details, tool signatures, and process steps before creating pages.
3. **Preserve history.** Append to `Notes & History` sections rather than overwriting. Update `updated:` frontmatter.
4. **Be precise with tool docs.** Tool pages must have exact parameter names and types. Ambiguous docs break the agent.
5. **Flag stubs explicitly.** If a tool or concept page is created as a stub (incomplete), add `status: stub` to frontmatter and note what's missing.
6. **Keep process steps self-contained.** Each step should say exactly which tool to call and what to pass. The agent shouldn't have to infer.
7. **Registry is authoritative.** If a tool isn't in `registry.md`, the agent should not call it.
8. **Update log and index on every operation.** No exceptions.
9. **Never modify `raw/`.** It is the source of truth.
