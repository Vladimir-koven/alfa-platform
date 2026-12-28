
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    POETRY_VIRTUALENVS_CREATE=false \
    POETRY_NO_INTERACTION=1

WORKDIR /app

RUN pip install --no-cache-dir "poetry>=2,<3"

COPY pyproject.toml poetry.lock ./

COPY src ./src
COPY alembic.ini ./
COPY migrations ./migrations

RUN poetry install --only main --no-root --no-ansi

EXPOSE 8000

CMD ["sh", "-c", "alembic upgrade head && uvicorn alfa_platform.main:create_app --factory --host 0.0.0.0 --port 8000 --reload"]
