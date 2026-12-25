# Run the knowledge_engine web app with uvicorn.
FROM python:3.12-slim

# Do not write .pyc files, and print logs right away.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Copy only the files pip needs, then install the package.
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir .

# fly.toml sends traffic to this port (internal_port).
EXPOSE 8080

# Shell form (no square brackets): the shell swaps ${PORT:-8080} for $PORT, or 8080 if PORT is unset.
# exec makes uvicorn replace the shell, so uvicorn gets the stop signal from Fly.
CMD exec uvicorn knowledge_engine.app:app --host 0.0.0.0 --port ${PORT:-8080}
