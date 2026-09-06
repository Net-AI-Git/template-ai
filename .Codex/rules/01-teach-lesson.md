# Phase 0 — Teach Lesson (Read Before Writing ANY Code)

> MANDATORY: This file governs every feature, agent, tool, orchestration flow, prompt, repository, service, external call, test, and experiment. It is a **pointer index** — it does not restate rules, only points to where each rule lives. The ruleset stays resident for the whole session; use Section 2 to look up the files that govern the task type at hand rather than re-reading everything per task.
> Next phases: [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) → [`.cursor/rules/03-code-quality.mdc`](../../.cursor/rules/03-code-quality.mdc) → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc).

## SECTION 1: ARCHITECTURE (one-line map)

```
routes/ → orchestration/ → agents/ → tools/ → services/ → repositories/ → external
   └────────────────────────────────→ services/ → repositories/ → external

schemas/ define contracts; prompts/ hold production LLM instructions; tests/ hold prompt experiments.
```

`task_data` + `flow_id` flow through every layer. Constants live in [`src/conts.py`](../../src/conts.py:1). FastAPI deps live in [`src/dependencies.py`](../../src/dependencies.py:1).

## SECTION 2: WHAT TO READ BEFORE EACH TASK
For every task type below, read the listed files **in order** before writing code.

- **New non-agent feature** → [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) Sections 1, 4, 5 → [`.cursor/rules/src-services.mdc`](../../.cursor/rules/src-services.mdc:1) → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc).
- **New agentic feature** → [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) Sections 1, 3, 4 → [`.cursor/rules/src-orchestration.mdc`](../../.cursor/rules/src-orchestration.mdc:1) → [`.cursor/rules/src-agents.mdc`](../../.cursor/rules/src-agents.mdc:1) → [`.cursor/rules/src-tools.mdc`](../../.cursor/rules/src-tools.mdc:1) → [`.cursor/rules/src-prompts.mdc`](../../.cursor/rules/src-prompts.mdc:1).
- **New agent** → [`.cursor/rules/src-agents.mdc`](../../.cursor/rules/src-agents.mdc:1) → [`.cursor/rules/src-prompts.mdc`](../../.cursor/rules/src-prompts.mdc:1).
- **New agent tool** → [`.cursor/rules/src-tools.mdc`](../../.cursor/rules/src-tools.mdc:1) → [`.cursor/rules/src-services.mdc`](../../.cursor/rules/src-services.mdc:1).
- **New orchestration flow** → [`.cursor/rules/src-orchestration.mdc`](../../.cursor/rules/src-orchestration.mdc:1) → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc).
- **New or modified prompt** → [`.cursor/rules/src-prompts.mdc`](../../.cursor/rules/src-prompts.mdc:1) → consuming agent or GPT repository.
- **New prompt experiment** → [`.cursor/rules/tests.mdc`](../../.cursor/rules/tests.mdc:1) → [`.cursor/rules/src-prompts.mdc`](../../.cursor/rules/src-prompts.mdc:1).
- **New repository (or new repo method)** → [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) Section 1 → [`.cursor/rules/src-repositories.mdc`](../../.cursor/rules/src-repositories.mdc:1) → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc).
- **New service** → [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) Sections 4, 5 → [`.cursor/rules/src-services.mdc`](../../.cursor/rules/src-services.mdc:1) → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc).
- **DB connection / new Oracle method** → [`.cursor/rules/src-repositories.mdc`](../../.cursor/rules/src-repositories.mdc:1) → [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) Section 3 (SQL placement).
- **OpenTelemetry log** → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc) → [`opensearch_repository.py`](../../src/repositories/opensearch_repository.py:1).
- **Monitor (OpenSearch PPL query)** → [`opensearch_repository.py`](../../src/repositories/opensearch_repository.py:1) (`get_data_from_opensearch`, `publish_metrics`) → [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc).
- **Redis usage** → [`redis_repository.py`](../../src/repositories/redis_repository.py:1) → [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) Section 3 (constants placement).
- **GPT / LLM repository** → [`.cursor/rules/src-repositories.mdc`](../../.cursor/rules/src-repositories.mdc:1) → [`reference/gpt_feature_name_repository.py`](../../.cursor/rules/reference/gpt_feature_name_repository.py:1).
- **CRM call** → [`.cursor/rules/src-repositories.mdc`](../../.cursor/rules/src-repositories.mdc:1).
- **Pydantic schema** → [`.cursor/rules/src-schemas.mdc`](../../.cursor/rules/src-schemas.mdc:1).
- **FastAPI route** → [`.cursor/rules/src-routes.mdc`](../../.cursor/rules/src-routes.mdc:1).

## SECTION 3: HARD RULE
- Never write code without completing the read list above for the matching task type.
- If a rule file and the existing code disagree → STOP, surface the conflict, do not pick a side.
- If the task does not match any row in Section 2 → ask, do not guess.
