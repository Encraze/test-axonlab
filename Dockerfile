# --- frontend build ---
FROM node:20-alpine AS frontend
# Optional: pass --build-arg NPM_STRICT_SSL=false to build behind a TLS-inspecting
# corporate proxy (Zscaler etc.). Defaults to secure verification.
ARG NPM_STRICT_SSL=true
WORKDIR /fe
COPY frontend/package*.json ./
RUN if [ "$NPM_STRICT_SSL" = "false" ]; then npm config set strict-ssl false; fi && npm ci
COPY frontend/ ./
RUN npm run build

# --- backend runtime (also serves the built SPA) ---
FROM python:3.11-slim AS runtime
# Optional: pass --build-arg PIP_TRUSTED_HOST="pypi.org files.pythonhosted.org" to
# build behind a TLS-inspecting corporate proxy. Defaults to secure verification.
ARG PIP_TRUSTED_HOST=""
WORKDIR /app
COPY backend/pyproject.toml ./
COPY backend/app ./app
RUN if [ -n "$PIP_TRUSTED_HOST" ]; then export PIP_TRUSTED_HOST="$PIP_TRUSTED_HOST"; fi && \
    pip install --no-cache-dir .
COPY --from=frontend /fe/dist ./static
ENV STATIC_DIR=/app/static
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
