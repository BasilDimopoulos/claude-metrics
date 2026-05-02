---
title: Overview — Autonomous Marketing Agent
type: overview
created: 2026-05-02
updated: 2026-05-02
---

# Overview: Autonomous Marketing Agent

**Last updated:** 2026-05-02
**Clients:** 0 active
**Tools documented:** 0
**Processes documented:** 0

---

## What This Agent Does

This agent operates on behalf of marketing clients. It fetches performance data from Meta Ads and Google Ads, generates structured reports, and creates ad content. It uses this wiki as its knowledge base — reading client context, following documented processes, and calling tools whose signatures are fully specified here.

---

## How to Navigate This Wiki

| I need to... | Start here |
|---|---|
| Get context on a client | [[clients/]] — one page per client |
| Know what tools are available | [[tools/registry]] — master tool table |
| Follow a process (e.g. build a report) | [[processes/]] — step-by-step guides |
| Understand a metric or term | [[concepts/]] — definitions and formulas |

**Traversal order for any task:** client page → process page → tool registry → tool detail pages → concepts (if needed)

---

## Active Clients

| Client | Platform | Campaigns | Profile |
|--------|----------|-----------|---------|
| SABIC | Meta | as-eq-2026-retention, as-eq-2026-prospecting | [[clients/sabic/profile]] |

---

## Available Processes

| Process | Description | Link |
|---------|-------------|------|
| Daily Report | 9-metric daily performance summary with day-over-day + weekly comparisons and conditional red flags | [[processes/daily-report]] |
| Daily Report Setup | One-time launchd scheduler installation | [[processes/daily-report-setup]] |
| Weekly Report | Mon–Sun weekly summary with WoW comparisons, per-campaign breakdown, multi-platform combined view | [[processes/weekly-report]] ⚠️ stub |

---

## Platform Coverage

| Platform | Status | Auth Method |
|----------|--------|------------|
| Meta Ads | ⬜ not configured | |
| Google Ads | ⬜ not configured | |

---

## Open Questions

- What tools are available in the agent's tool-call environment?
- What is the reporting output format expected by clients?
- Are there shared creative guidelines across clients or is it fully per-client?

---

## Evolution

- **2026-05-02** — Wiki initialized. Domain defined: autonomous marketing agent for Meta + Google Ads. Structure set with clients/, tools/, processes/, concepts/.
