# notebooks/ — Agent Guide

## Purpose
Jupyter notebooks for **experimentation only**: prompt tuning, evaluation, ad-hoc analysis. Not part of the runtime.

## Contains
- One notebook per experiment, named by topic (e.g. `<experiment_name>_experimenting.ipynb`).

## Coding Rules (specific to this directory)
- Notebooks **must not** be imported by [`../services/`](../services/), [`../repositories/`](../repositories/), [`../routes/`](../routes/), or [`../schemas/`](../schemas/).
- Notebooks **must not** be included in the Docker image — verify [`../../Dockerfile`](../../Dockerfile:1) and [`../../.dockerignore`](../../.dockerignore:1) keep this directory out.
- Clear cell outputs before committing — no large binary blobs, no embedded credentials, no PII.
- Experimental code that proves valuable graduates to a proper module in [`../services/`](../services/) or [`../repositories/`](../repositories/) — the notebook stays as a historical record but is **not** the source of truth.

## Forbidden in this directory
- No production secrets, no real customer data, no API keys hard-coded.
- No reliance on outputs from this directory by any runtime module.

## See Also
- [`../AGENTS.md`](../AGENTS.md:1) — package overview.
