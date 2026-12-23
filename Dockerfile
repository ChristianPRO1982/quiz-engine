FROM python:3.12-slim

WORKDIR /app

ENV UV_PROJECT_ENVIRONMENT=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock /app/
RUN uv sync --frozen --no-dev

COPY quiz_engine /app/quiz_engine
COPY alembic /app/alembic
COPY alembic.ini config.ini /app/
RUN pybabel compile -d quiz_engine/i18n/locales -D messages

EXPOSE 8000

CMD ["/app/.venv/bin/uvicorn", "quiz_engine.app:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers"]
