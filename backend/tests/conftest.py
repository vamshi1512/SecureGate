from __future__ import annotations

import os
from collections.abc import AsyncIterator

import pytest
from asgi_lifespan import LifespanManager
from httpx import ASGITransport, AsyncClient

from app.core.config import get_settings
from app.db.session import dispose_engine
from app.main import create_app


@pytest.fixture()
async def client(tmp_path) -> AsyncIterator[AsyncClient]:
    db_path = tmp_path / "securegate-test.db"
    os.environ["SECUREGATE_DATABASE_URL"] = f"sqlite+aiosqlite:///{db_path}"
    os.environ["SECUREGATE_SEED_ON_START"] = "true"
    os.environ["SECUREGATE_METRICS_ENABLED"] = "false"
    os.environ["SECUREGATE_TASK_MODE"] = "inline"
    get_settings.cache_clear()
    await dispose_engine()

    app = create_app()
    async with LifespanManager(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as test_client:
            yield test_client

    await dispose_engine()
    get_settings.cache_clear()


async def login_headers(client: AsyncClient, email: str = "admin@securegate.dev", password: str = "Admin123!") -> dict[str, str]:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
