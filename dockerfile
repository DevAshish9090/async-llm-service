# Stage 1: Build dependencies
FROM python:3.12-slim AS builder

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

WORKDIR /app

# Use the Python already in this image
ENV UV_PYTHON_DOWNLOADS=0

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --no-install-project

# Stage 2: Runtime
FROM python:3.12-slim

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH"

# Only the service file, not the tests
COPY learning/day5_testing/final_app.py ./learning/day5_testing/

# Run as a normal user instead of root
RUN useradd --no-create-home appuser
USER appuser

EXPOSE 8000

CMD ["uvicorn", "final_app:app", "--app-dir", "learning/day5_testing", "--host", "0.0.0.0", "--port", "8000"]