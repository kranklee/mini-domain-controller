import os

os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key"

import anyio
from httpx import ASGITransport, AsyncClient

from app.main import app


async def async_request(method: str, url: str, **kwargs):
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        return await client.request(method, url, **kwargs)


def test_health_returns_200() -> None:
    response = anyio.run(async_request, "GET", "/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
