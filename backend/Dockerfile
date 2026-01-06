# Use Python 3.12 slim image
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv for fast dependency management
RUN pip install --no-cache-dir uv

# Copy dependency files
COPY pyproject.toml ./

# Install dependencies only (not the package itself yet)
RUN uv pip install --system --no-cache \
    fastapi>=0.110.0 \
    uvicorn[standard]>=0.27.0 \
    pydantic>=2.6.0 \
    pydantic-settings>=2.1.0 \
    motor>=3.3.2 \
    redis>=5.0.1 \
    aiofiles>=23.2.1 \
    pyyaml>=6.0.1 \
    jsonschema>=4.21.1 \
    python-multipart>=0.0.9 \
    sse-starlette>=2.0.0 \
    autogen-agentchat>=0.7.5 \
    autogen-ext[openai]>=0.7.5 \
    pybreaker>=1.0.0 \
    tenacity>=8.2.3 \
    structlog>=24.1.0 \
    watchfiles>=0.21.0 \
    python-json-logger>=2.0.7

# Copy application code
COPY app/ ./app/
COPY personas/ ./personas/

# Create non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
