# Risk Compliance Tracker API

Production-ready backend for tracking risks, controls, evidence, tasks, and audit events.

## Features

- FastAPI + SQLAlchemy 2.0 with layered architecture
- JWT auth with refresh token rotation and revocation
- RBAC with ownership checks
- Audit trail for all write operations
- Filtering + pagination on list endpoints
- Structured logging and request IDs
- Docker and Alembic migrations

## Architecture

- API layer: routers
- Service layer: business logic
- Repository layer: data access
- Models: SQLAlchemy ORM
- Schemas: Pydantic v2
- Core: config, logging, security, middleware, exceptions

## Quickstart (Docker)

1. Copy the environment template:

	copy .env.example .env

2. Build and start the stack:

	docker-compose up --build

3. Run migrations:

	alembic upgrade head

4. Open the API docs:

	http://localhost:8000/docs

## Quickstart (Local)

1. Create and activate a Python 3.12+ environment.
2. Install dependencies:

	pip install -e ".[dev]"

3. Start Postgres and set DATABASE_URL in .env.
4. Run migrations:

	alembic upgrade head

5. Start the API:

	uvicorn app.main:app --reload

## Environment variables

See .env.example for the full list. Important values:

- DATABASE_URL
- JWT_SECRET_KEY
- JWT_REFRESH_SECRET_KEY
- CORS_ORIGINS
- RATE_LIMIT_DEFAULT

Note: Default secrets are for local development only.

## Admin bootstrap

Create a default admin user inside the API container:

python -m app.scripts.create_user

## Tests

Run the full pytest suite (uses a local Postgres test database):

scripts\run_tests.ps1

## Developer commands

Makefile targets:

run
test
lint
format
typecheck
migrate
