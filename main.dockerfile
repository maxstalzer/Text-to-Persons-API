FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

# Copy pyproject.toml
COPY pyproject.toml ./

# Sync dependencies to create the .venv
RUN uv sync --no-dev

# FIX: Copy the nested main.py directly into the /app root inside the container
COPY src/TextPersonsAPI/main.py ./main.py

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# Because we copied it to the /app root as main.py, this command stays the same
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]