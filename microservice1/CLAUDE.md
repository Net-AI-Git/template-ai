# <TODO: service name>

<!-- Service identity card. This is the only CLAUDE.md in this tree and the team owns it.
     It holds what is true of THIS service only. The binding standards are elsewhere and
     load on their own — do not restate them here. Keep it under 30 lines. -->

## What this service does
<TODO: one sentence — the business capability this service owns.>

## Shape
FastAPI — `main.py` builds the app, `src/routes/` holds the endpoints.
Run: `.venv/Scripts/python -m uvicorn main:app` · health `GET /api/ping`

## Active layers
`services` · `repositories` · `routes` · `schemas`
Repositories present: `crm` · `redis` · `splunk`
Unused template stubs still on disk: `doci` · `pinecone` · `embeddings` — delete what this service will not use.
No Oracle repository. No GPT repository.

## Service-specific commands
<TODO: anything beyond the standard install/run — migrations, data prep, a cron entry point, a test command.>

## Notes
<TODO: what a new engineer would otherwise have to ask — external systems it talks to,
non-obvious env vars, known constraints.>
