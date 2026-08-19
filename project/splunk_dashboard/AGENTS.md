# splunk_dashboard/ — Agent Guide

## Purpose
Version-controlled Splunk dashboard artifacts — exported dashboard definitions and the SPL queries that power them. Authored and consumed by humans (ops, dev, SRE). **Not loaded by the runtime** — the microservice never reads from this directory.

## Contains
- `*.xml` / `*.json` — dashboard definitions exported from Splunk (Simple XML or Dashboard Studio JSON), one file per dashboard.
- `*.spl` — standalone SPL queries that back panels in the exported dashboards (one query per file, or grouped by dashboard).
- Optional `README.md` per dashboard describing what it monitors, the source `index` / `sourcetype`, and the alerts wired to it.

## Coding Rules (specific to this directory)
- One dashboard per file. Filename = dashboard name in `snake_case` (e.g. `service_overview.xml`).
- Every dashboard file MUST have a matching `<name>.spl` (or a `queries/` subdir with the panel queries) so the SPL is reviewable without opening Splunk.
- SPL queries MUST consume logs produced by [`../src/repositories/splunk_repository.py`](../src/repositories/splunk_repository.py:1) — match the `status` / `flow_id` / `content` fields it emits, and respect the conventions in [`../docs/splunk.md`](../docs/splunk.md:1).
- Re-export from Splunk after every meaningful change (new panel, query edit, layout change). Hand-editing exported XML/JSON is allowed only for trivial fixes (typos, tokens) — structural edits go through Splunk's UI then re-export.
- Dashboards reference indexes / sourcetypes via tokens (`$index$`, `$env$`) so the same file works across dev / staging / prod.
- When a code change alters log shape (new `status`, renamed field), the dashboards that read it MUST be updated in the same change set — never let dashboards silently break.

## Forbidden in this directory
- No executable code (`.py`, `.sh`).
- No runtime imports from here — the microservice MUST NOT read these files at startup or request time.
- No real credentials, HEC tokens, or hardcoded production hostnames — use Splunk tokens / environment variables.
- No customer PII embedded in saved search results or example panels.
- No dashboards built on `index=*` or `sourcetype=*` — every query MUST be scoped.

## See Also
- [`../docs/splunk.md`](../docs/splunk.md:1) — HEC ingestion rules + SPL / `spath` conventions the dashboards rely on.
- [`../src/repositories/splunk_repository.py`](../src/repositories/splunk_repository.py:1) — the log producer whose output these dashboards visualize.
- [`../../.Codex/rules/04-error-and-logging.md`](../../.Codex/rules/04-error-and-logging.md:1) — the `STARTING` / `FINISHED` / `ERROR` log contract the dashboards filter on.
