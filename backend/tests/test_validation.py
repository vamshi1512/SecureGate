from __future__ import annotations

from tests.conftest import login_headers


async def test_project_creation_requires_a_repository_or_image_source(client):
    headers = await login_headers(client, email="analyst@securegate.dev", password="Analyst123!")

    response = await client.post(
        "/api/v1/projects",
        headers=headers,
        json={
            "name": "Empty Asset",
            "description": "Missing repository and image metadata.",
            "owner_team": "Application Security",
        },
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"


async def test_accepted_risk_update_requires_a_reason(client):
    headers = await login_headers(client, email="analyst@securegate.dev", password="Analyst123!")

    findings = await client.get("/api/v1/findings?severity=critical", headers=headers)
    finding = findings.json()["items"][0]

    response = await client.patch(
        f"/api/v1/findings/{finding['id']}",
        headers=headers,
        json={"status": "accepted_risk"},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["error"]["code"] == "validation_error"


async def test_scan_summary_contract_returns_explicit_buckets(client):
    headers = await login_headers(client, email="analyst@securegate.dev", password="Analyst123!")

    response = await client.get("/api/v1/scans", headers=headers)

    assert response.status_code == 200
    summary = response.json()["items"][0]["summary"]
    assert set(summary["severity"]) == {"critical", "high", "medium", "low", "info"}
    assert set(summary["category"]) == {"code", "dependency", "container", "secret"}
    assert set(summary["status"]) == {"open", "in_review", "resolved", "accepted_risk"}
