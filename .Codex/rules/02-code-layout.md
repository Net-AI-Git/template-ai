# Phase 1 — Code Layout

> Phase 0 → [`01-teach-lesson.md`](01-teach-lesson.md) | Next → [`03-code-quality.md`](03-code-quality.md) → [`04-error-and-logging.md`](04-error-and-logging.md)
> Repository + prompt specifics → [`project/src/repositories/AGENTS.md`](../../project/src/repositories/AGENTS.md)
> **Scope:** *where* code lives — files, directories, layers, placement, layer contracts. Per-function quality (size, formatting, variables, minimalism, data safety) lives in [`03-code-quality.md`](03-code-quality.md).

## SECTION 1: FILE & DIRECTORY STRUCTURE — FLAT, NOT NESTED

> Why flat: a feature's blast radius must be readable from the file tree alone. One predictable path per artifact means a reviewer finds any feature without searching, and deleting a feature touches a known, finite set of files.

- Services: `services/<feature_name>_service.py` — one file per feature, directly in `services/`.
- GPT repos: `repositories/gpt_<feature_name>_repository.py` — one file per feature.
- Oracle DB: all features share `repositories/oracle_repository.py` (methods added to same class).
- CRM: all features share `repositories/crm_repository.py`.
- Shared infra: `redis_repository.py`, `opensearch_repository.py` in `repositories/`.
- Pydantic schemas: all `BaseModel` classes MUST live under `schemas/`.
- Do NOT create subdirectories per feature. Feature files are self-contained — all logic stays in its own file(s).
- New feature scope: new service file + new GPT repo file (if LLM) + new methods in oracle/crm repos (if needed) + one call in orchestrator. NO other files modified.

## SECTION 2: NAMING CONVENTIONS

> Why names must be self-explaining: this codebase carries no comments, docstrings, or type hints ([`03-code-quality.md`](03-code-quality.md) Section 5), so the name is the only thing telling the next reader what an artifact does. `feature_10` forces a hunt through Jira to answer a question the name should have answered.

- Classes: `OracleRepository`, `CrmRepository`, `Gpt<FeatureName>Repository`.
- Features named by purpose only — never by number (`feature_10` → `<meaningful_name>`).
- Functions MUST NOT start with `_` and MUST have descriptive, meaningful names that convey their purpose.
- Constants use `UPPER_SNAKE_CASE`, descriptive names.

## SECTION 3: LAYER PLACEMENT — WHERE DOES X LIVE

> Why one home per concern: every external dependency stays swappable and auditable from a single file. Searching one file answers "what SQL do we run", "what do we send to CRM", "what do we prompt the model" — a guarantee that leaked SQL or a stray CRM call destroys.

- **SQL** → `oracle_repository.py` only. `text(...)` defined inside the function body — never at class or module level. SQL MUST NOT appear in service or GPT files.
- **CRM API** → `crm_repository.py` only. CRM calls MUST NOT appear in service/GPT/Oracle files. Payload body of **1–3 lines** → service calls `CrmRepository.send_to_crm()` directly with the payload inline (no wrapper method — see [`03-code-quality.md`](03-code-quality.md) Section 5). Payload body of **4+ lines** → dedicated method in `crm_repository.py`.
- **Prompts** → inline inside the GPT repository method only. No `prompts/` directory, no `PromptManager`. Model params (`seed`, `top_p`) directly in `client.chat.completions.create()` — no constants. Full prompt standards → [`repositories/AGENTS.md`](../../project/src/repositories/AGENTS.md) Section E.
- **Pydantic `BaseModel`** → `schemas/` only.
- **Constants** → `conts.py` per microservice. Never inline in functions/classes.

## SECTION 4: ORCHESTRATOR CONTRACT

> Why `task_data` + `flow_id` travel whole: every layer logs the same full context through OpenTelemetry, so one `flow_id` reconstructs an entire run in OpenSearch. Unpacking into positional fields breaks that trace and forces a signature change on every layer whenever a field is added.

- Calls only services/repositories. No inline helpers, business logic, or prompts.
- New feature = exactly one new call to `run_<feature_name>(task_data, flow_id)`.
- `task_data` and `flow_id` MUST flow through ALL layers: orchestrator → service → repository. Each layer extracts only what it needs from `task_data`.

**BAD:** `run_<feature_name>(field_a, field_b, flow_id)`
**GOOD:** `run_<feature_name>(task_data, flow_id)`

## SECTION 5: SERVICE ENTRY-POINT CONTRACT

> Why the entry-point stays logic-free and last: reading the bottom of the file gives the whole feature flow in one screen, and every step above it can be read or changed in isolation.

- Entry-point: `run_<feature_name>(task_data, flow_id)` — MUST be the LAST function in the file.
- Contains zero inline logic — only calls sub-functions sequentially (readable "table of contents").
- All helpers defined above it. Max 2 levels deep. No deep chains `A→B→C→D` — flatten. Each sub-function does one complete, self-contained piece of work.
- `run_` prefix reserved for the single entry-point only.
