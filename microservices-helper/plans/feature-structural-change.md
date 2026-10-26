# feature/structural-change — Implementation Plan

**Status:** In Progress
**Author:** itzhakne
**Created:** 2026-09-16
**Target Completion:** TBD

## Goal

Close the thirteen verified defects found by auditing `.claude/rules/`, the two service trees and the shared helper against the Claude Code documentation. The ruleset currently contradicts itself and the code it governs: rule `02` bans a naming convention that four other places still mandate, two rule files disagree on the canonical GPT repository signature, path globs miss the cron service shape entirely while over-reaching into out-of-scope trees, several instruction files point at paths that do not exist, and `.claude/` is tracked as a gitlink with no `.gitmodules` so a fresh clone receives none of it. An agent following `01-teach-lesson.md` Section 3 literally must stop and escalate before writing its first line of code.

## Success Criteria

- Reading any `<service>/src/**/*.py` loads `02`, `03` and `04`, and `03` no longer loads on `dev-docs/`, `.claude/claude-code-docs/` or `.claude/skills/`.
- A file named `run_<service_name>_cron.py` at a service root loads both `02` and `04`.
- Rule `02` and the shipped `example_feature_service.py` agree on the service entry-point shape — no `01` Section 3 conflict remains.
- `04` REFERENCE EXAMPLES and `reference/gpt_feature_name_repository.py` declare the same signature for the same method.
- A repository-wide search for `template_service` returns zero hits.
- Every `SplunkRepository.log_event` call in both services passes `level=`.
- Both services expose shared `Request` / `Response` from `src/schemas/api.py`, and every route imports from there.
- No file under `.claude/` or any `CLAUDE.md` links to a path that does not exist.
- ~~A plain `git clone` of the workspace yields a populated `.claude/`.~~ Dropped — see the cancelled submodule decision below.

## Architectural Decisions

- **`run_` convention is restored; rule `02` yields to the code.** The service entry point stays a module-level function named `run_<feature>(task_data, flow_id)`. `02` lines 18, 56, 61, 62, 71 and 72 change; `04` line 83-84 drops its `class FeatureNameService:` wrapper so the example is module-level; `03` line 21 gets refreshed wording. Service code and `<service>/src/services/CLAUDE.md` are not touched for this axis.
- **Schema file naming: the code yields to rule `02`.** `src/schemas/request.py` and `src/schemas/response.py` merge into `src/schemas/api.py` in both services, and `src/routes/example_feature.py` lines 5-6 update to a single import. This is deliberately the opposite direction from the `run_` decision.
- **`gpt_responses.py` pointer is removed from `01-teach-lesson.md` Section 2 only.** Rule `02` keeps the convention at lines 26, 28 and 48, so the shared home for LLM `response_format` models is still stated in exactly one place. The file is created with the first GPT feature, not now.
- **`reference/gpt_feature_name_repository.py` is rewritten to comply** — `task_data` enters the signature per `02` Section 4, the `template_service.*` imports become relative, and the log calls use `content=task_data` with `content={"error": repr(err), "task_data": task_data}` on ERROR per `04` Sections 3 and 7.
- **`03` path scope narrows** from `**/*.py` to the workspace's own Python only, matching the precision `02` and `04` already use.
- **`02` and `04` gain `"*/run_*_cron.py"`**, the cron entry-point shape that `01` Section 1 and `06` line 42 both define but neither rule matched.
- **A project `.claude/settings.json` is created**, carrying `permissions.deny` for `dev-docs/` and the hook surface the project currently lacks entirely.
- **`.claude/` stays a submodule — cancelled 2026-09-16.** The gitlink (mode `160000`) has no `.gitmodules` beside it, so a clone by anyone other than its author yields an empty `.claude/`. That only matters when a second person clones this workspace, which is not the case today, so the migration was dropped rather than performed. The reasoning is recorded in `.claude/PORTABILITY.md` under **How this copy is distributed** for whenever that changes.
- Changes span both service trees in one change, approved in advance by the author, so the two clones do not drift.

## Scope

**In:**
- `.claude/rules/01-teach-lesson.md` — Section 2 GPT row.
- `.claude/rules/02-code-layout.md` — lines 18, 56, 61, 62, 71, 72; `paths:` frontmatter.
- `.claude/rules/03-code-quality.md` — line 21; `paths:` frontmatter.
- `.claude/rules/04-error-and-logging.md` — lines 83-84; `paths:` frontmatter.
- `.claude/rules/reference/gpt_feature_name_repository.py` — full rewrite.
- `.claude/settings.json` — new file.
- `.claude/PORTABILITY.md` — the verified glob-anchoring finding, the `03` over-reach warning, and the distribution decision.
- `microservice1/src/schemas/` and `microservice2/src/schemas/` — `request.py` + `response.py` merge into `api.py`.
- `microservice1/src/routes/example_feature.py` and `microservice2/src/routes/example_feature.py` — import update.
- `microservice1/src/services/example_feature_service.py` and `microservice2/src/services/example_feature_service.py` — add `level=` to three `log_event` calls each.
- `microservices-helper/postman/CLAUDE.md` — the dead `../test_data_generator/data/use_cases/` clause.
- `microservices-helper/tests/CLAUDE.md` — indexing, so it can load at all.

**Out:**
- ~~Migrating nested `CLAUDE.md` files into `.claude/rules/`.~~ **Moved in-scope on 2026-09-16** and completed — see the amendment below.
- `dev-docs/` — a separate repository, untouched.
- `<service>/src/services/CLAUDE.md`, and any service code beyond the schema merge and the `level=` fix.
- `splunk_repository.py`, Docker files and dependency manifests — approval-gated per `05`, and no defect found in them.
- Creating `src/schemas/gpt_responses.py` in either service.

## Final Deliverable

A workspace where the ruleset is internally consistent and agrees with the code it governs: one naming convention for service entry points stated in exactly one place, one canonical GPT repository signature shared by the rule and its reference implementation, `paths:` globs that cover both the FastAPI and the cron service shapes and nothing outside the workspace's own source, shared API schemas in a single `api.py` per service, no instruction file pointing at a nonexistent path, and a `.claude/` directory that a teammate actually receives when they clone the repository. An agent starting a new feature on a clean checkout completes Phase 0 through Phase 3 without hitting a single rule-versus-code conflict.

## SDD(s) Impacted

- none

## Rollback Strategy

Manual — the author reverts independently; no automated rollback defined.

## Amendment — 2026-09-16

The plan shipped with three decisions reversed mid-flight. Recorded here rather than rewritten above,
so the reasoning stays visible.

1. **The `CLAUDE.md` migration moved from out-of-scope to done.** All 26 nested `CLAUDE.md` files were
   deleted and replaced by path-scoped rules. Only `./CLAUDE.md`, `./.claude/CLAUDE.md` and a short
   per-service identity card remain. `.gitkeep` was added to the two `src/notebooks/` directories and
   to `postman/`, which held nothing but their guide.
2. **The rules landed flat, not nested.** Two sessions built competing layouts — `layers/` + `areas/`
   against flat numbered `05`, `10`–`17`, `20`–`24` — and both loaded at once, so every service file
   pulled each standard twice. The documentation supports either (`memory.md:187`,
   `claude-directory.md:169`), so the tie broke on project-internal grounds: the flat scheme matches
   the existing `00`–`06` convention and was already indexed by `00-overview.md`. The nested set was
   deleted.
3. **The service entry point stays a module-level `run_<feature_name>` function.** Rule `02` yielded to
   the code rather than the reverse, dropping its class-and-`@staticmethod` requirement. The opposite
   call was made for schemas, where the code yielded and `request.py` + `response.py` merged into
   `api.py`.

Two glob defects were found and fixed while migrating: `03-code-quality.md` matched every `.py` in the
tree including vendored mirrors, and `20-docs-sdd.md` reached into a separate repository the workspace
map declares out of scope.

## Amendment — 2026-09-17

4. **`evaluations/` and `notebooks/` moved from the service roots to the shared root.** Both were
   empty in both services and both are cross-service artifacts, so keeping a per-service copy would
   have guaranteed drift the moment either filled up. The four `src/` directories were deleted and one
   pair created under the shared root. `15-data.md` now globs `*/evaluations/**/*` and
   `16-notebooks.md` globs `*/notebooks/**/*`; `16`'s second glob `*/src/**/*.ipynb` was deliberately
   kept rather than widened to `*/**/*.ipynb`, which would have reached into `dev-docs/`. The file
   numbers stayed `15` / `16` — renumbering into the shared-root `20`–`24` range was rejected as churn
   with no behavioural effect, since `paths:` and not the number decides what loads. `05-service-shape.md`,
   `.claude/CLAUDE.md` and `PORTABILITY.md` list the two directories as shared.

5. **`certificates/` left both service roots, and cert resolution became env-only.** Unlike the two
   directories above, this one had a live runtime consumer: `crm_repository.py` built
   `../../certificates` from `__file__`, which resolves to the service root. Moving the directory
   without touching the code would have pointed that path at nothing, and repointing it at the shared
   root would have made service code read from a sibling unit — forbidden by `05-service-shape.md`,
   and outside the Docker build context besides. So the constants `CERTIFICATES_DIR`, `DEV_CERT_PATH`
   and `PROD_CERT_PATH` were deleted and `resolve_cert_path` reduced to `os.getenv("SOA_CERT_PATH")`.
   The service now locates its certificate the same way it locates every other secret, and the file
   can sit anywhere the deployment mounts it — including the shared root, which already had its own
   `certificates/`. Cost accepted: `SOA_CERT_PATH` is now mandatory and the dev/prod `.pfx` fallback
   is gone. `ENVIRONMENT` lost its only reader and was dropped from both `.env.example` files.

## Open Questions

- **Two workspace maps.** `./CLAUDE.md` and `./.claude/CLAUDE.md` both exist and both load;
  `memory.md:157` says discovered files concatenate rather than override, so this is duplication that
  will drift, not a failure. Which one survives is a user decision and was deliberately left open.
- **Nothing was verified by running.** No `.venv` exists and `fastapi` is not installed, so the schema
  merge — the one change that alters an import path — has been checked only by byte-compiling the
  edited files and by confirming no module still imports `schemas.request` or `schemas.response`.
  `pip install -r requirements.txt` then starting the app is the check that would close this.
