# AGENTS.md — Project Memory (Cursor)

> Auto-loaded by Cursor at session start. This is a **pointer index only** — the canonical, binding ruleset lives under [`.cursor/rules`](.cursor/rules) and is the single source of truth. Do NOT duplicate or paraphrase those rules here.

## Read Before Writing Any Code (binding, in order)

1. [`.cursor/rules/00-overview.mdc`](.cursor/rules/00-overview.mdc) — ruleset map + enforcement order.
2. [`.cursor/rules/01-teach-lesson.mdc`](.cursor/rules/01-teach-lesson.mdc) — Phase 0: what to read before each task type.
3. [`.cursor/rules/02-code-layout.mdc`](.cursor/rules/02-code-layout.mdc) — Phase 1: file structure, naming, layer placement.
4. [`.cursor/rules/03-code-quality.mdc`](.cursor/rules/03-code-quality.mdc) — Phase 2: function size, formatting, minimal code.
5. [`.cursor/rules/04-error-and-logging.mdc`](.cursor/rules/04-error-and-logging.mdc) — Phase 3: single try/except, OpenTelemetry logging.

Reference implementation: [`.cursor/rules/reference/gpt_feature_name_repository.py`](.cursor/rules/reference/gpt_feature_name_repository.py) — canonical GPT repository shape.

## Skills (auto-invoked)

Skill definitions live in [`.cursor/skills`](.cursor/skills). Each reads its rules fresh from [`.cursor/rules`](.cursor/rules):
- `create-skill` / `update-skill` — manage skills under `.cursor/skills/`.
- `create-rule` / `update-rule` — manage rules under `.cursor/rules/`.
- `create-command` / `update-command` — redirect legacy command requests to repository skills.
- `code-review` — validate changed files against every rule (read-only).
- `sync-sdd` — reconcile code changes with a chosen SDD.
- `create-opensearch-tech-dashboard` — build an OpenSearch technical dashboard from a service's emitted `OpenSearchRepository.log_event` events.

## Directory-Scoped Standards

Directory-scoped standards live under [`.cursor/rules/`](.cursor/rules/) (`src.mdc`, `src-services.mdc`, `src-repositories.mdc`, and the other directory files). Runtime agent boundaries live in `orchestration/`, `agents/`, `tools/`, and `prompts/`; external-system rules live in `repositories/`. Start at [`.cursor/rules/src.mdc`](.cursor/rules/src.mdc).

## Communication & Behavior

- Default to the shortest correct answer; show the diff, don't narrate it.
- Skip preamble, filler, and request recaps; use bullets for three or more items.
- Work peer-to-peer as a senior AI/backend engineer; reliability and clarity beat cleverness.
- Read the relevant code/rules before proposing changes — never edit blind.
- For multi-file changes, list the intended files before editing; stop before touching files outside the requested scope.
- Never invent APIs, names, or rule clauses; inspect the source or state the uncertainty.
- Match the language the user writes in (Hebrew → Hebrew); code and identifiers stay English.
- When a request conflicts with a rule → state the conflict in one sentence and stop; the rule wins.
- Report verification precisely: distinguish verified results from untested changes and name the check that would confirm them.

## Enforcement

On any conflict between this file and [`.cursor/rules`](.cursor/rules), the canonical ruleset wins. This file never overrides it.
