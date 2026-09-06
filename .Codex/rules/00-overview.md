# Official Project Ruleset — Microservices

> These rules are MANDATORY. Cursor reads them through the root `AGENTS.md` before code tasks. They are not reference documents — they are binding standards. All generated and reviewed code MUST comply.

## Rule Files (apply in order)

1. [`.cursor/rules/01-teach-lesson.mdc`](../../.cursor/rules/01-teach-lesson.mdc) — Phase 0: pointer index — what to read before building a feature, agent, tool, orchestration flow, prompt, repository, service, or external integration. Consult its Section 2 map to find the files that govern the task type at hand.
2. [`.cursor/rules/02-code-layout.mdc`](../../.cursor/rules/02-code-layout.mdc) — Phase 1: file structure, naming conventions, layer placement, orchestrator + service entry-point contracts. Apply when **writing new code, creating files, or implementing a feature**.
3. [`.cursor/rules/03-code-quality.mdc`](../../.cursor/rules/03-code-quality.mdc) — Phase 2: function size, formatting, variable hygiene, control flow, minimal code, data safety. Apply **after code is written**.
4. [`.cursor/rules/04-error-and-logging.mdc`](../../.cursor/rules/04-error-and-logging.mdc) — Phase 3: single try/except pattern, OpenTelemetry logging, no silent failures. Apply **after code works (hardening)**.

## Directory-Scoped Standards

Directory-specific standards live in [`.cursor/rules/`](../../.cursor/rules/) as `src-*.mdc` files. Repository separation rules live in [`.cursor/rules/src-repositories.mdc`](../../.cursor/rules/src-repositories.mdc); prompt standards live in [`.cursor/rules/src-prompts.mdc`](../../.cursor/rules/src-prompts.mdc).

## Reference Implementation

- [`reference/gpt_feature_name_repository.py`](../../.cursor/rules/reference/gpt_feature_name_repository.py) — the canonical GPT repository implementation that all `gpt_<feature_name>_repository.py` files MUST mirror.

## Enforcement

- When generating code: read Phase 0 → follow Phase 1 → review against Phase 2 → harden with Phase 3.
- When touching any code under [`src/repositories`](../../src/repositories), the directory's [`.cursor/rules/src-repositories.mdc`](../../.cursor/rules/src-repositories.mdc) is binding in addition to the rules above.
- When touching agents, tools, orchestration, prompts, or tests, the matching `.cursor/rules` directory file is binding in addition to the rules above.
- When any conflict arises, the stricter, more specific rule wins.
- An approved waiver document under [`docs/spec`](../../docs/spec) may explicitly waive a named standard for the file(s) it scopes; that waiver overrides the standard only where stated.
