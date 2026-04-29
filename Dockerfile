# ── Frontend build stage ──
FROM node:20-slim AS frontend

WORKDIR /app/webui
COPY webui/package.json webui/package-lock.json* ./
RUN npm ci
COPY webui/ .
RUN npm run build

# ── Python build stage ──
FROM python:3.12-slim AS builder

WORKDIR /app
COPY pyproject.toml .
COPY src/ src/

RUN pip install --no-cache-dir .

# ── Runtime stage ──
FROM python:3.12-slim

# Install system deps for weasyprint
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf2.0-0 \
        libffi-dev libcairo2 && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY src/ src/
COPY config/ config/
COPY templates/ templates/

# Copy built frontend
COPY --from=frontend /app/webui/dist /app/webui/dist

# Create data dirs
RUN mkdir -p /app/data/chroma /app/output

# Environment
ENV AIDOCS_OUTPUT__OUTPUT_DIR=/app/output
ENV AIDOCS_RAG__VECTOR_STORE__PATH=/app/data/chroma

EXPOSE 8000

CMD ["uvicorn", "ai_docgen.api.app:app", "--host", "0.0.0.0", "--port", "8000"]
