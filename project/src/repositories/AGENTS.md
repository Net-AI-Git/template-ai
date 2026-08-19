# repositories/ — Agent Guide

> Directory-scoped standards for all external-system access (Oracle / CRM / GPT / shared infra). Loaded by Codex and binding for every file under `project/src/repositories/`.

## Purpose
All external-system access. Three repository categories live here, **never mixed**:
- **Oracle DB** → single `oracle_repository.py` (shared by all features; add when first Oracle feature is needed).
- **CRM** → single `crm_repository.py` (shared by all features; add when first CRM feature is needed).
- **GPT / LLM** → one file per feature: `gpt_<feature_name>_repository.py`.
- **Shared infra** → [`redis_repository.py`](redis_repository.py:1), [`opensearch_repository.py`](opensearch_repository.py:1). Optional vendor-client stubs shipped as reusable examples: [`pinecone_repository.py`](pinecone_repository.py:1), [`doci_repository.py`](doci_repository.py:1), [`embeddings_repository.py`](embeddings_repository.py:1) — delete any your service does not use.

If a feature needs Oracle + CRM + GPT, the **service** coordinates between them — never the repositories themselves.

---

## SECTION A — Oracle (`oracle_repository.py`)
- Single class `OracleRepository` with engine as class-level attribute.
- All methods `@staticmethod`. SQL `text(...)` strings written **inside the method body** — never at class or module scope.
- Methods grouped by feature, new features appended at the bottom. Each method handles its own connection + commit.
- Every method accepts `task_data` and `flow_id`. Logs the full `task_data` via [`opensearch_repository.py`](opensearch_repository.py:1) for batch traceability.
- **No business logic** — no threshold comparisons, no conditional derivations, no data transformations. The service computes values; the repository persists them ready-made.
- Imports: `os`, `dotenv`, `sqlalchemy` (`create_engine`, `text`, `Engine`), `OpenSearchRepository`.

## SECTION B — GPT (`gpt_<feature_name>_repository.py`)
- One file per feature. Class name: `Gpt<FeatureName>Repository`.
- `AzureOpenAI` client as a class-level attribute. No factory, no dataclass, no `lru_cache`.
- All methods `@staticmethod`. Each method accepts `task_data` (and extracts what it needs internally) + `flow_id`.
- Prompts written **inline in the method**, inside the `messages` list passed to `client.chat.completions.create()`. No module-level / class-level prompt constants, no `SYSTEM_PROMPT`, no `USER_PROMPT_TEMPLATE`.
- Model params (`seed`, `top_p`, `temperature`) passed **directly** in the API call. No `MODEL_PARAMS` constants. Deployment name via `os.getenv()` inline.
- `json.loads()` happens **in the same method**, immediately after `response.choices[0].message.content`. Parsing is part of the GPT contract, never offloaded to the service.
- Plain-text responses: return `response.choices[0].message.content` as-is, no parsing.
- Header comment at the very top of the file describing input/output examples — **the only comment exception** in the codebase.
- Imports: `os`, `json`, `httpx`, `AzureOpenAI`, `dotenv`, `OpenSearchRepository`.

## SECTION C — CRM (`crm_repository.py`)
- Single class `CrmRepository` with session/cert as class-level mechanism.
- Shared infra at the top: `get_session`, `reset_session`, `resolve_cert_path`, `send_to_crm`.
- `@classmethod` for session-state methods; `@staticmethod` for stateless ones.
- Simple payloads (**1–3 lines** of construction) → the service calls `CrmRepository.send_to_crm()` directly (no wrapper).
- Complex body (**4+ lines** of payload construction or logic) → a dedicated method on `CrmRepository`.
- No trivial per-feature wrappers that only construct a dict and delegate.
- Imports: `os`, `ssl`, `tempfile`, `time`, `requests`, `urllib3`, `cryptography`, `dotenv`, `OpenSearchRepository`.

## SECTION D — General (every repository)
- No abstractions, no indirection (no dataclasses, factories, generic callers).
- Code duplication across repositories is acceptable — simplicity beats DRY.
- Each repository owns its client/engine/session; logic lives directly in the methods.
- Single top-level `try/except Exception` per method. STARTING log before `try`, ERROR log inside `except`, FINISHED log after the block (see [`.Codex/rules/04-error-and-logging.md`](../../../.Codex/rules/04-error-and-logging.md:1)).
- ERROR log content: `{"error": repr(err), "task_data": task_data}`.

---

## SECTION E — Prompt Standards (apply when writing/modifying a GPT prompt)

### E.1 — Placement
- Prompts are **inline** inside the method, directly in the `messages` list.
- No external prompt files. No YAML / JSON / Jinja2 / `string.Template`. No `prompts/` directory lookups. No `PromptManager`.
- Model parameters inline in `client.chat.completions.create()` (`seed`, `top_p`, `temperature`).

### E.2 — Message Structure
- Use the exact list-of-objects format:
  ```python
  messages=[
      {"role": "system", "content": [{"type": "text", "text": "...prompt text..."}]},
      {"role": "user",   "content": [{"type": "text", "text": f"PROVIDED_OBJECT:\n{user_input}"}]},
  ]
  ```
- Never use the shorthand `"content": "string"` form.
- Multiple inputs → multiple `content` objects inside **one** user message — not multiple user messages.

### E.3 — System Prompt Text Format
- Wrap the entire prompt in `[INSTRUCTIONS]...[/INSTRUCTIONS]`.
- Section headers MUST appear in this exact order, exact casing, exact wording:
  1. `[DEFINITIONS]...[/DEFINITIONS]` — domain terms (see E.6).
  2. `ROLE:` — one sentence.
  3. `TASK:` — what to do.
  4. `RULES:` — numbered or bulleted strict rules.
  5. `CONFIDENCE SCORE (integer 1–5):` — scale definition (see E.7).
  6. `RESPONSE FORMAT:` — exact output spec.
  7. `[EXAMPLE 01]...[/EXAMPLE_01]` — concrete input/output (see E.4).
- Do NOT use variations like `STRICT RULES:`, `CRITICAL RULE:`, `ANSWER FORMAT:`, `RESPONSE:`.
- The system message is a **regular string** (`"""..."""`) — never an f-string. Only the user message uses f-string for variable injection.
- The multi-line prompt indentation inside the method is correct and expected — do NOT flatten or dedent. This is the **only** place multi-line code is allowed.

### E.4 — Examples
- Use `[EXAMPLE 01]...[/EXAMPLE_01]` (two-digit numbered).
- Include at least one empty / edge-case example (e.g. `Answer: []`).
- Use realistic Hebrew data that mirrors production. Include the `"score"` field at varying confidence levels (including < 4).
- Examples MUST use real production data. Before inserting examples, **ask the user** where real examples can be found (test files, DB exports, Ground Truth files). Never invent example transcripts, intents, or outputs.

### E.5 — Reference Implementation
- Canonical example: [`.Codex/rules/reference/gpt_feature_name_repository.py`](../../../.Codex/rules/reference/gpt_feature_name_repository.py:1).

### E.6 — Definitions Section
- When the prompt uses domain-specific terms the LLM cannot infer, include a `[DEFINITIONS]` block at the top of `[INSTRUCTIONS]`.
- Domain terms appear in **UPPERCASE** throughout the prompt (definitions, rules, task, examples).
- Only define terms specific to this domain — not common English words. Terms not in the definitions list MUST NOT be uppercased.

### E.7 — Mandatory Confidence Score
- Every prompt MUST instruct the LLM to return a **CONFIDENCE SCORE** (integer 1–5) per item, with the scale spelled out:
  ```
  CONFIDENCE SCORE (integer 1–5):
    5 = Certain — explicitly and clearly present in the input
    4 = High confidence — strong evidence supports this
    3 = Moderate — some evidence but ambiguous
    2 = Low — weak or indirect evidence
    1 = Very low — barely mentioned, speculative
  ```
- The response format MUST include a `"score"` field per result item.

### E.8 — Response Format & Parsing
- Every prompt MUST explicitly forbid markdown wrappers:
  `- Do NOT wrap the response in markdown code blocks (no \`\`\`json or \`\`\`).`
- For JSON: specify exact structure, exact keys + types, an inline example, and the empty-result form (`[]` or `{}`).
- `json.loads()` lives in the same repository method, right after the API call.
- Plain-text responses: return the raw string; no parsing.

### E.9 — Confidence-Score Filtering (lives in the service, not here)
- The repository returns the **full unfiltered list** with all scores.
- The **service layer** filters to `score >= MIN_CONFIDENCE_THRESHOLD` (constant in [`../conts.py`](../conts.py:1), value `4`).
- Items below the threshold MUST NOT be persisted or sent to CRM. Filtering is a business decision, kept out of the repository.

---

## Forbidden in this directory
- No cross-mixing: the Oracle file has no GPT/CRM code; CRM has no SQL/GPT; GPT has no SQL/CRM.
- No module-level / class-level SQL constants. No module-level prompt constants.
- No `PromptManager`, no `prompts/` lookup, no YAML/Jinja templates.
- No `DELETE` + `INSERT` for idempotent writes — use MERGE/UPSERT or check-then-insert.
- No type hints, no docstrings, no inline comments (the GPT-file header comment is the only exception).
- No defensive edge-case checks — happy path only; the single top-level `try/except` catches the rest.
- No abstractions, no factories, no dataclasses for "configuration".

## See Also
- [`.Codex/rules/02-code-layout.md`](../../../.Codex/rules/02-code-layout.md:1) — file layout, naming, layer placement.
- [`.Codex/rules/03-code-quality.md`](../../../.Codex/rules/03-code-quality.md:1) — function size, formatting, minimal code.
- [`.Codex/rules/04-error-and-logging.md`](../../../.Codex/rules/04-error-and-logging.md:1) — single try/except + OpenTelemetry event shape.
- [`.Codex/rules/reference/gpt_feature_name_repository.py`](../../../.Codex/rules/reference/gpt_feature_name_repository.py:1) — canonical GPT repository.
- [`project/docs/AGENTS.md`](../../docs/AGENTS.md:1) — per-feature SDD layout (no global SDD).
