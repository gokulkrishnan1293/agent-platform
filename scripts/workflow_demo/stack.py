"""A private stack for the demo: a scratch database, an API on its own port and workers it can kill.
The developer's own `make dev` stack and database are never touched."""

import os
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

import httpx
from alembic import command
from sqlalchemy import create_engine, text

from platform_db import alembic_config, get_engine

ROOT = Path(__file__).resolve().parents[2]
PORT = 8100


class Stack:
    def __init__(self, env: dict[str, str]) -> None:
        self.env = env
        self.processes: list[subprocess.Popen] = []

    def start(self, *args: str) -> subprocess.Popen:
        process = subprocess.Popen([sys.executable, "-m", *args], cwd=ROOT, env=self.env)
        self.processes.append(process)
        return process

    def worker(self) -> subprocess.Popen:
        return self.start("platform_worker")

    def stop(self) -> None:
        for process in self.processes:
            process.kill()
            process.wait()


def _migrate(url: str) -> None:
    engine = create_engine(url)
    with engine.begin() as conn:
        config = alembic_config()
        config.attributes["connection"] = conn
        command.upgrade(config, "head")
    engine.dispose()


def _wait_for_api(api: httpx.Client) -> None:
    for _ in range(60):
        try:
            if api.get("/health").status_code == 200:
                return
        except httpx.TransportError:
            pass
        time.sleep(0.5)
    raise TimeoutError("the demo API did not start")


@contextmanager
def private_stack():
    """Yields (api client, stack) on a new migrated database, dropped afterwards."""
    name = f"platform_demo_{uuid4().hex[:8]}"
    admin = get_engine().execution_options(isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    url = get_engine().url.set(database=name).render_as_string(hide_password=False)
    blobs = tempfile.mkdtemp(prefix="workflow-demo-")
    env = os.environ | {"DATABASE_URL": url, "LLM_MODE": "fake", "BLOB_DIR": blobs}
    stack = Stack(env)
    try:
        _migrate(url)
        loop = "platform_api.server_loop:new_loop"
        stack.start(
            "uvicorn",
            "platform_api:create_app",
            "--factory",
            "--loop",
            loop,
            "--port",
            str(PORT),
            "--log-level",
            "warning",
        )
        with httpx.Client(base_url=f"http://localhost:{PORT}", timeout=30) as api:
            _wait_for_api(api)
            yield api, stack
    finally:
        stack.stop()
        with admin.connect() as conn:
            conn.execute(text(f'DROP DATABASE "{name}" WITH (FORCE)'))
