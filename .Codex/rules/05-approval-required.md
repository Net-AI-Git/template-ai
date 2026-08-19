# Phase 4 — Approval-Required Actions

> MANDATORY: The following actions are **never** performed without explicit user approval in the current turn. Prior approval does not carry over.

## SECTION 1: ACTIONS REQUIRING EXPLICIT APPROVAL
- Changing any existing SDD file.
- Modifying [`splunk_repository.py`](../../project/src/repositories/splunk_repository.py:1).
- Changing Docker files: [`Dockerfile`](../../project/Dockerfile:1), [`docker-compose.yaml`](../../project/docker-compose.yaml:1), [`.dockerignore`](../../project/.dockerignore:1).
- Adding, removing, or changing packages — [`requirements.txt`](../../project/requirements.txt:1), [`pyproject.toml`](../../project/pyproject.toml:1), or any other dependency manifest.
- Running any shell command via the `Bash` tool (bash, cmd, or PowerShell).

## SECTION 2: PROTOCOL
- Before performing any action above, STOP and ask the user for approval in one focused message.
- State exactly what will change (file + diff summary) or which command will run (verbatim).
- Wait for explicit approval. Silence ≠ approval. Ambiguity ≠ approval.
- Approval is scoped to the single action approved — not to follow-ups.
