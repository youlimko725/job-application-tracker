# Job Tracker App

A job application tracker. Each application has a company, role, status,
job posting URL, notes, and the date you applied. Built with FastAPI,
SQLModel, PostgreSQL, React, TypeScript, and Docker, from the Full Stack
FastAPI Template.

[![Test Docker Compose](../../actions/workflows/test-docker-compose.yml/badge.svg)](../../actions/workflows/test-docker-compose.yml)
[![Test Backend](../../actions/workflows/test-backend.yml/badge.svg)](../../actions/workflows/test-backend.yml)

## Job Tracker

Track job applications instead of the template's generic items. Each application has a company, role, status (`applied`, `screening`, `interview`, `offer`, `rejected`), job posting URL, notes for interview prep and follow-ups, and the date you applied.

API: `GET /api/v1/applications/` (with an optional `?status=` filter), `GET /api/v1/applications/{id}`, `POST /api/v1/applications/`, `PUT /api/v1/applications/{id}`, `DELETE /api/v1/applications/{id}`. Applications are owner-only unless you are a superuser.

## Technology Stack and Features

- ⚡ [**FastAPI**](https://fastapi.tiangolo.com) for the Python backend API.
  - 🧰 [SQLModel](https://sqlmodel.tiangolo.com) for the Python SQL database interactions (ORM).
  - 🔍 [Pydantic](https://docs.pydantic.dev), used by FastAPI, for the data validation and settings management.
  - 💾 [PostgreSQL](https://www.postgresql.org) as the SQL database.
- 🚀 [React](https://react.dev) for the frontend.
  - 🧩 Built into the backend application and served by FastAPI on the same domain as the API.
  - 💃 Using TypeScript, hooks, [Vite](https://vitejs.dev), and other parts of a modern frontend stack.
  - 🎨 [Tailwind CSS](https://tailwindcss.com) and [shadcn/ui](https://ui.shadcn.com) for the frontend components.
  - 🤖 An automatically generated frontend client.
  - 🧪 [Playwright](https://playwright.dev) for end-to-end testing.
  - 🦇 Dark mode support.
- ☁️ [FastAPI Cloud](https://fastapicloud.com) for deployment.
- 🐋 [Docker Compose](https://www.docker.com) for local services and self-hosted deployment.
  - 📞 [Traefik](https://traefik.io) as a reverse proxy with automatic HTTPS.
- 🔒 Secure password hashing by default.
- 🔑 JWT (JSON Web Token) authentication.
- 📫 Email-based password recovery.
- ✉️ [React Email](https://react.email) for email templates.
- 📬 [Mailpit](https://mailpit.axllent.org) for local email testing during development.
- ✅ Tests with [Pytest](https://pytest.org).
- 🏭 CI (continuous integration) and CD (continuous deployment) based on GitHub Actions.

### Dashboard Login

![Dashboard login screenshot](img/login.png)

### Dashboard - Admin

![Admin dashboard screenshot](img/dashboard.png)

### Dashboard - Applications

![Applications dashboard screenshot](img/dashboard-items.png)

### Dashboard - Dark Mode

![Dark mode dashboard screenshot](img/dashboard-dark.png)

### React Email Templates

![Email templates screenshot](img/react-email.png)

### Mailpit - Local Email Testing

![Mailpit screenshot](img/mailpit.png)

### Interactive API Documentation

![API docs](img/docs.png)

## Quick Start

Run it locally in 3 commands (Docker Compose):

```bash
cp .env.example .env   # then edit .env and set SECRET_KEY, FIRST_SUPERUSER_PASSWORD and POSTGRES_PASSWORD
docker compose up --build
```

Then open http://localhost:5173 for the app and http://localhost:8000/docs for the interactive API docs. The default admin account is the `FIRST_SUPERUSER` from your `.env`.

Without Docker, see [development.md](./development.md) for the local FastAPI + Vite workflow.

## Architecture

```text
React + TypeScript frontend (Vite, Tailwind, shadcn/ui)
        │  served by FastAPI on the same domain
        ▼
FastAPI backend (SQLModel / Pydantic)
        │  JWT auth, owner-only access to applications
        ▼
PostgreSQL (Alembic migrations in backend/app/alembic/versions/)
```

- `backend/app/models.py` — `User` and `Application` SQLModel tables. `Application` has `company`, `role`, `status`, `job_url`, `notes`, `applied_date`, `owner_id` (FK to `user.id`, cascade delete).
- `backend/app/api/routes/applications.py` — the 5 CRUD endpoints under `/api/v1/applications/`, plus an optional `?status=` filter on the list endpoint. Regular users only ever see their own applications; superusers see all.
- `backend/app/crud.py` — `create_application` used by the API and the tests.
- `frontend/src/routes/_layout/applications.tsx` — the Applications page (company, role, status badge, notes, add/edit/delete).
- `frontend/src/client/` — TypeScript client generated from the backend OpenAPI spec. Regenerate it with `bash scripts/generate-client.sh` (see below).

## Metrics / Results

- **14 backend tests** for applications in `backend/tests/api/routes/test_applications.py`: create (incl. defaults and invalid-status rejection), read, list, filter by status, update status/notes, delete — plus 404 and owner-only (403) checks on read, update, and delete.
- **5 API endpoints**: `GET /api/v1/applications/`, `GET /api/v1/applications/{id}`, `POST /api/v1/applications/`, `PUT /api/v1/applications/{id}`, `DELETE /api/v1/applications/{id}`.
- **1 Alembic migration** (`c3a1f2b8d456`): creates the `application` table, drops the template's `item` table.
- **0 remaining references** to the template's `Item` model in backend code, frontend code, or tests (only the Alembic migration history and generic shadcn/ui component names such as `FormItem` remain).
- Tests have not been executed on this machine yet — see [Testing](#testing) below.

## Testing

Backend tests (pytest) need a running PostgreSQL — they hit the real database from `DATABASE_URL`. From the repo root:

```bash
# 1. Start Postgres
docker compose up -d db

# 2. From the backend directory, apply migrations, then run tests
cd backend
uv run bash scripts/prestart.sh
uv run pytest tests/api/routes/test_applications.py   # just the application tests
uv run pytest tests/                                   # all backend tests
```

Or use the backend helper script (pytest with coverage, run from `backend/`):

```bash
bash scripts/test.sh
```

Frontend checks (requires `bun install` first):

```bash
bun run lint                      # Biome lint + format check across the repo
bun run --filter frontend build   # TypeScript typecheck (tsc) + Vite build
```

### Regenerating the frontend client

The TypeScript client in `frontend/src/client/` is generated from the backend's OpenAPI spec. After changing any backend model or route, regenerate it:

```bash
bash scripts/generate-client.sh
```

This starts from the backend (it runs the app with `uv run` to dump `openapi.json`), runs `openapi-ts` in the frontend, then runs `bun run lint`. After regenerating, verify the frontend still typechecks and lints:

```bash
bun run lint
```

## Backend Development

Backend docs: [backend/README.md](./backend/README.md).

## Frontend Development

Frontend docs: [frontend/README.md](./frontend/README.md).

## Deployment

FastAPI Cloud deployment: [deployment.md](./deployment.md).

Self-hosted deployment with Docker Compose: [deployment-docker-compose.md](./deployment-docker-compose.md).

## Development

General development docs: [development.md](./development.md).

This includes the local FastAPI and Vite workflow, Docker Compose services, `.env` configuration, and more.

## Release Notes

Check the file [release-notes.md](./release-notes.md).

## License

The Full Stack FastAPI Template is licensed under the terms of the MIT license.
