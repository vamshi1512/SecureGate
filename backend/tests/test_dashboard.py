from __future__ import annotations

from tests.conftest import login_headers


async def test_dashboard_overview_returns_seeded_metrics(client):
    headers = await login_headers(client)

    response = await client.get("/api/v1/dashboard/overview", headers=headers)

    assert response.status_code == 200
    body = response.json()
    assert len(body["metrics"]) == 4
    assert len(body["vulnerable_projects"]) >= 1
    assert any(bucket["count"] >= 0 for bucket in body["severity_breakdown"])
    assert len(body["recent_scans"]) >= 4
