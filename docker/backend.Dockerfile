# Production image for the ERP Billing Demo FastAPI backend.
#
# Build context is the erp-billing-demo/ project root, e.g.:
#   docker build -f docker/backend.Dockerfile -t erp-billing-backend .
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY backend/requirements.txt ./
RUN pip install -r requirements.txt

COPY backend/ ./

EXPOSE 8000

# On startup: apply migrations, seed the default admin user (idempotent),
# then start the API server.
CMD ["sh", "-c", "alembic upgrade head && python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
