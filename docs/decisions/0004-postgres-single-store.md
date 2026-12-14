# 0004 Postgres is the single store

Status: Accepted · 2026-12-14

## Decision
Postgres 16 with pgvector, run with Docker Compose, holds registry, runs, events, jobs, memory, evals and LangGraph
checkpoints. SQLAlchemy 2 with psycopg 3; schema changes only through Alembic migrations in `packages/db`. Files and
large payloads go to blob storage (local directory now, S3 later) with references in rows.

## Consequences
- No Redis, no separate vector database, no file or SQLite memory backend.
- pgvector is installed but unused until embeddings are added.

## Replaces
SPEC_v2's "DATA_DIR files first, Postgres later" and "file/SQLite memory first".
