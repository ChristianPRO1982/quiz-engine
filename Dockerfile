FROM python:3.12-slim

WORKDIR /app

ENV UV_PROJECT_ENVIRONMENT=/app/.venv
ENV PATH="/app/.venv/bin:$PATH"

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock /app/
RUN uv sync --frozen --no-dev

COPY quiz_engine /app/quiz_engine
COPY docs/policy /app/docs/policy
COPY alembic /app/alembic
COPY alembic.ini config.ini /app/
RUN pybabel compile -d quiz_engine/i18n/locales -D messages

EXPOSE 8000

CMD ["/app/.venv/bin/python", "-m", "quiz_engine.startup"]
