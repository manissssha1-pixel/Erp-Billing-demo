# Deployment Guide

This guide covers running the full ERP Billing Demo stack (PostgreSQL,
FastAPI backend, React frontend) with Docker Compose, and notes for adapting
it to a production environment.

## Architecture

```
                ┌────────────────────┐
   browser ───► │ frontend (nginx)   │  :8080 → :80
                │  - serves React SPA │
                │  - proxies /api/*  ─┼──┐
                └────────────────────┘  │
                                          ▼
                ┌────────────────────┐
                │ backend (FastAPI)  │  :8000
                │  - REST API        │
                │  - Alembic + seed  │
                └─────────┬──────────┘
                          │
                          ▼
                ┌────────────────────┐
                │ db (PostgreSQL 16) │  :5432 (internal)
                └────────────────────┘
```

Each service is built from the Dockerfiles in [`../docker/`](../docker/):

| File | Purpose |
|---|---|
| `docker/backend.Dockerfile` | Installs backend dependencies, runs `alembic upgrade head` + `python -m app.seed` on startup, then `uvicorn` |
| `docker/frontend.Dockerfile` | Builds the Vite app, serves it with nginx |
| `docker/nginx.conf` | Serves the SPA and proxies `/api/*` to the `backend` service |

## Quick Start

Requires Docker and Docker Compose.

```bash
cd erp-billing-demo
cp .env.example .env
# Edit .env: set SECRET_KEY and POSTGRES_PASSWORD to your own values.

docker compose up -d --build
```

- Frontend: http://localhost:8080
- Backend API docs: http://localhost:8000/docs
- Health check: http://localhost:8000/api/v1/health

On first start, the backend container automatically runs database
migrations and seeds a default admin account:

```
Email:    admin@example.com
Password: Admin@123
```

**Change this password immediately** (via the Users page, signed in as
Admin) in any environment beyond local evaluation.

To stop the stack:

```bash
docker compose down       # stop containers, keep the postgres_data volume
docker compose down -v     # also delete the database volume
```

## Environment Variables

All variables are read from `.env` in the project root by Docker Compose
(see [`.env.example`](../.env.example)).

| Variable | Used by | Description |
|---|---|---|
| `POSTGRES_USER` / `POSTGRES_PASSWORD` / `POSTGRES_DB` | `db`, `backend` | PostgreSQL credentials and database name |
| `SECRET_KEY` | `backend` | JWT signing key — **must** be a long random value in production |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `backend` | JWT lifetime in minutes |
| `ALLOWED_ORIGINS` | `backend` | CORS allow-list for browsers calling the API directly (comma-separated) |
| `FRONTEND_PORT` | `frontend` | Host port the SPA is published on (default `8080`) |
| `BACKEND_PORT` | `backend` | Host port the API is published on (default `8000`) |

The frontend container does not need its own `VITE_API_URL`: it is built
with the default `/api/v1` base URL, which nginx proxies to the `backend`
service on the internal Docker network (see `docker/nginx.conf`).

## Database Migrations

Migrations run automatically on backend container startup. To run them
manually against a running stack:

```bash
docker compose exec backend alembic upgrade head
```

To create a new migration after changing SQLAlchemy models:

```bash
docker compose exec backend alembic revision --autogenerate -m "describe change"
docker compose exec backend alembic upgrade head
```

## Production Notes

This setup is intended as a portfolio/demo reference. Before using it as a
template for a real deployment, consider:

- **Secrets**: never commit `.env`; inject `SECRET_KEY` and database
  credentials via your platform's secret manager.
- **TLS**: terminate HTTPS in front of the `frontend` service (e.g. a
  reverse proxy / load balancer) — the bundled nginx config serves plain
  HTTP only.
- **Database**: the `db` service and `postgres_data` volume are convenient
  for local/demo use. In production, prefer a managed PostgreSQL instance
  and point `DATABASE_URL` at it instead of running Postgres in a container.
- **CORS**: set `ALLOWED_ORIGINS` to the exact origin(s) the frontend is
  served from if the API is ever called cross-origin.
- **Backups**: schedule regular backups of the PostgreSQL data if not using
  a managed database service.
- **Scaling**: the backend is stateless (JWT auth, no server-side sessions)
  and can be horizontally scaled behind a load balancer; run migrations as a
  separate one-off step rather than on every replica's startup in that case.

## Running Without Docker

For local development without containers, see:

- [`../backend/README.md`](../backend/README.md) — Python virtualenv,
  PostgreSQL, Alembic, seeding, `uvicorn --reload`
- [`../frontend/README.md`](../frontend/README.md) — `npm install`,
  `npm run dev` (Vite dev server with API proxy)
