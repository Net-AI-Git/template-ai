# CLAUDE.md — Project Memory (Claude Code)

> Auto-loaded by Claude Code at session start. This is a **pointer index only** — the canonical, binding ruleset lives under [`.claude/rules/`](.claude/rules/) and is the single source of truth. Do NOT duplicate or paraphrase those rules here.

## Read Before Writing Any Code (binding, in order)

1. [`.claude/rules/00-overview.md`](.claude/rules/00-overview.md) — ruleset map + enforcement order.
2. [`.claude/rules/01-teach-lesson.md`](.claude/rules/01-teach-lesson.md) — Phase 0: what to read before each task type.
3. [`.claude/rules/02-code-layout.md`](.claude/rules/02-code-layout.md) — Phase 1: file structure, naming, layer placement.
4. [`.claude/rules/03-code-quality.md`](.claude/rules/03-code-quality.md) — Phase 2: function size, formatting, minimal code.
5. [`.claude/rules/04-error-and-logging.md`](.claude/rules/04-error-and-logging.md) — Phase 3: single try/except, Splunk logging.
6. [`.claude/rules/05-approval-required.md`](.claude/rules/05-approval-required.md) — Phase 4: actions requiring explicit approval.

Reference implementation: [`.claude/rules/reference/gpt_feature_name_repository.py`](.claude/rules/reference/gpt_feature_name_repository.py) — canonical GPT repository shape.

## Skills (auto-invoked)

Skill definitions live in [`.claude/skills/`](.claude/skills/). Each reads its rules fresh from [`.claude/rules/`](.claude/rules/):
- `create-skill` / `update-skill` — manage skills under `.claude/skills/`.
- `create-rule` / `update-rule` — manage rules under `.claude/rules/`.
- `create-command` / `update-command` — manage slash commands under `.claude/commands/`.
- `code-review` — validate changed files against every rule (read-only).
- `sync-sdd` — reconcile code changes with a chosen SDD.
- `create-splunk-tech-dashboard` — build a Splunk tech dashboard XML from a service's emitted `SplunkRepository.log_event` events.

## Directory-Scoped Standards

Each subdirectory under [`project/src/`](project/src/) has a nested `CLAUDE.md` that is binding inside that directory. Claude Code auto-loads a subdirectory's `CLAUDE.md` when it reads files in that directory. The most detailed is [`project/src/repositories/CLAUDE.md`](project/src/repositories/CLAUDE.md) (Oracle/GPT/CRM/Redis/Splunk + prompt standards). Start at [`project/src/CLAUDE.md`](project/src/CLAUDE.md).

## Communication & Behavior

- Default to the shortest correct answer; show the diff, don't narrate it.
- Read the relevant code/rules before proposing changes — never edit blind.
- Match the language the user writes in (Hebrew → Hebrew); code and identifiers stay English.
- When a request conflicts with a rule → state the conflict in one sentence and stop; the rule wins.

## Approval-Required Actions

Never perform without explicit approval in the current turn (see [`.claude/rules/05-approval-required.md`](.claude/rules/05-approval-required.md)): changing an SDD, editing [`project/src/repositories/splunk_repository.py`](project/src/repositories/splunk_repository.py), changing Docker files, changing dependency manifests, or running any command via the `Bash` tool.

## Enforcement

On any conflict between this file and [`.claude/rules/`](.claude/rules/), the canonical ruleset wins. This file never overrides it.
