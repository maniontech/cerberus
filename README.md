# Cerberus | Local-first briefing

**Public portfolio demonstration · Python 3.10+ · standard library only**

Cerberus is my ongoing personal command-center project. This **sanitized, standalone demo** is a small AI-assisted implementation of its briefing architecture, not my original private installation. It is intentionally runnable without credentials, live accounts, proprietary data, or configuration changes.

[Portfolio](https://maniontech.github.io/) · [Technical case study](CASE_STUDY.md)

## What the demo demonstrates

- Concurrent independent RSS retrieval and bounded response parsing
- Timestamped, atomic JSON snapshots and explicit fresh/cached/unavailable states
- Graceful failure recovery and headline deduplication
- Reproducible fictional data by default; optional public HTTPS RSS sources

```text
  Sources / fixture feeds
            ↓
  Retrieve & parse concurrently
            ↓
  Timestamped local JSON snapshots
            ↓
  Deduplicate → terminal / JSON briefing
```

## Run locally

Clone or download this repository, then run:

```sh
python3 cerberus.py
python3 cerberus.py --offline
python3 cerberus.py --json
python3 -m unittest -v
```

The first run writes example JSON snapshots under `.cerberus-demo-cache/` in the current directory. Offline mode reads them without network access. A brand-new cache produces an explicit unavailable state. Example headlines are fictional.

To opt into a real public RSS endpoint, pass `--source name=https://...` with a valid feed URL. This is not required for the demo.

## Testing

The test suite uses isolated temporary directories and synthetic RSS. It checks fresh and offline states, retrieval failure, invalid cache and feed data, duplicate headlines, link validation, and path validation. The repository includes example CLI output from a local execution.

**Local verification:** 8 automated tests passed in the portfolio preparation environment. See [EXAMPLE_OUTPUT.txt](EXAMPLE_OUTPUT.txt) for a sample run.

## Scope and limitations

This is an intentionally small demonstration of the project's local-first principles, not the complete CerbHD interface or local LLM integration. It omits personal feed selections, market records, private directories, and original installation scripts. Feed formats and network availability may vary; cached information is not current.

## My role

I own the project requirements and design, direct AI-assisted implementation, operate and test the tools on macOS, and refine the workflow against actual needs. This public demo demonstrates selected engineering concepts in an independently reproducible form.
