# Cerberus / CerbHD
## Local-first personal command center

**Status:** Independent prototype; active development (December 2026 onward)  
**Role:** Project owner, product requirements, AI-assisted implementation direction, local operation and iterative testing  
**Stack:** Python, macOS Terminal, zsh, Ollama, HTTP APIs, RSS/XML, JSON, locally hosted dashboard

## Problem

Daily information is distributed across multiple websites, applications, and terminals. I wanted a single command center that consolidates my recurring information needs while keeping the user in control of their data and maintaining useful behavior when a network connection fails.

## Objectives

- Provide a central terminal and browser-based interface for daily information.
- Collect market snapshots and selected news from public sources on demand.
- Make saved information accessible offline, with clear freshness indicators.
- Support local AI conversation through an Ollama-backed workflow.
- Keep routine operation simple and avoid unnecessary cloud dependencies.

## Approach and architecture

```text
Public HTTP APIs / RSS / XML        Local AI model (Ollama)
                 |                              |
           Retrieval + parsing            Local AI chat
                 |
       Validation + ranking + filtering
                 |
        Timestamped local JSON cache
                 |
        Terminal / local web dashboard
```

The briefing application retrieves several independent feeds concurrently using Python's thread pool. It normalizes source content, filters relevance by topic and recency, and removes near-duplicate headlines. It saves successful responses locally with timestamps. If retrieval fails, the briefing distinguishes cached content from unavailable information rather than silently substituting data.

Market summaries use available quote and candle information to derive descriptive statistics, including the 200-day moving average and retracement levels where the historical inputs are available. The briefing also exposes source and freshness information.

The local AI chat and offline dashboard are complementary components. Network-dependent feeds require connectivity to refresh; local chat depends on an available local model. Offline support is a fallback, not an assertion that live information can be collected without a network.

## Implementation highlights

- Concurrent public data fetching and per-source error handling.
- RSS/XML and JSON parsing, input cleaning, relevance ranking, and headline deduplication.
- Timestamped JSON snapshots written through a temporary file and atomic replacement.
- Available, cached, and unavailable source states exposed in the briefing.
- Local shell shortcuts for opening the application and briefing.
- Modular terminal, web-dashboard, and local AI chat experiences.

## My contribution

I identified the daily tasks and information sources that mattered, defined the interface and offline requirements, directed successive AI-assisted implementation changes, installed the tools on my Mac, and assessed the resulting user experience. When requirements changed, I requested specific improvements to navigation, caching, data presentation, and launch commands. I use AI coding tools for implementation support while developing my own programming and systems understanding.

## Demo walkthrough

On the configured personal installation, open the dashboard using the unified `awaken` command or the existing CerbHD shortcut. Open the briefing and observe timestamps and source states. When online, refresh public data. When offline, compare cached and unavailable sections. If the local Ollama model is installed and running, open local chat without external model access.

A public demonstration should use neutral or synthetic content rather than exporting personalized records.

## Verification approach

The saved briefing and offline installer code establish the presence of local storage, error recovery, timestamping, and rollback mechanisms. The following are recommended repeatable acceptance tests; they are not newly measured results.

| Scenario | Expected behavior |
| --- | --- |
| Successful fetch | A fresh response is parsed and a timestamped snapshot is written. |
| Feed unavailable, cache present | The last saved response remains usable and is labeled cached. |
| Feed unavailable, no cache | The section reports unavailability rather than fabricating content. |
| Duplicate headlines | Substantially similar stories are filtered from the summary. |
| Offline local AI | Conversation works only when the configured local model is available. |

## Current limitations and next steps

- Public feeds and endpoints can change; parser behavior must be maintained.
- Cached content is not live, and source coverage is incomplete.
- Market and news sections depend on external data quality.
- Local model capabilities and response speed depend on the installed hardware and model.
- Next: add automated parser/cache tests, document installation dependencies, and prepare a scrubbed reproducible demo environment.

## Implementation references

Reviewed project artifacts: `CerberusBrief.py`, `CerberusOffline.py`, and the Cerberus/Nexus integration installer. The names identify personal project artifacts; the private installation and credentials are intentionally omitted.
