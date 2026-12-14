# Developer entry points. Needs uv, Node 20+ with npm, and Docker.
.PHONY: setup db-up db-down migrate dev api worker web lint lint-size lint-py lint-web fmt test test-py test-web

COMPOSE := docker compose -f deploy/docker-compose.yml
ALEMBIC := uv run alembic -c packages/db/alembic.ini

setup:
	uv sync --all-packages
	cd web && npm ci
	@test -f .env || (cp .env.example .env && echo "created .env from .env.example")

db-up:
	$(COMPOSE) up -d --wait

db-down:
	$(COMPOSE) down

migrate:
	$(ALEMBIC) upgrade head

dev:
	@$(MAKE) -j3 api worker web

api:
	uv run uvicorn platform_api:create_app --factory --reload --port 8000

worker:
	uv run python -m platform_worker

web:
	cd web && npm run dev

lint: lint-size lint-py lint-web

lint-size:
	uv run python scripts/check_file_size.py

lint-py:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy

lint-web:
	cd web && npm run lint

fmt:
	uv run ruff check --fix .
	uv run ruff format .
	cd web && npm run format

test: test-py test-web

test-py:
	uv run pytest

test-web:
	cd web && npm test
