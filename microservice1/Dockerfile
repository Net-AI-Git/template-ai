FROM        docker-local-repo.repo/general/builders/python:3.12.8 AS builder
WORKDIR     /src

ENV         PYTHONUNBUFFERED=1 \
            PYTHONDONTWRITEBYTECODE=1

COPY        requirements.txt ./
RUN         pip3 install --timeout=1000 -r requirements.txt
RUN         poetry config virtualenvs.in-project true

COPY        pyproject.toml poetry.lock* README.md ./
RUN         poetry install --no-interaction --no-ansi --only main

COPY        src ./src
COPY        static ./static
COPY        main.py ./
# --------------------------------------------------------------------
FROM        docker-local-repo.repo/general/builders/python:3.12.8 AS runtime
WORKDIR     /src

ENV         PYTHONUNBUFFERED=1 \
            PYTHONDONTWRITEBYTECODE=1

COPY        --from=builder /src/.venv ./.venv
COPY        --from=builder /src/src ./src
COPY        --from=builder /src/static ./static
COPY        --from=builder /src/main.py ./

EXPOSE      8000

CMD         [".venv/bin/uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
