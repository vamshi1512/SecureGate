from __future__ import annotations

from tests.conftest import login_headers


async def test_manual_scan_compare_and_findings_workflow(client):
    headers = await login_headers(client, email="analyst@securegate.dev", password="Analyst123!")

    projects = await client.get("/api/v1/projects", headers=headers)
    project_id = projects.json()["items"][0]["id"]

    scan_response = await client.post(
        "/api/v1/scans",
        headers=headers,
        json={"project_id": project_id, "trigger": "manual", "git_ref": "main", "scanner_profile": "full"},
    )

    assert scan_response.status_code == 201
    scan = scan_response.json()
    assert scan["status"] == "completed"
    assert scan["summary"]["total_findings"] >= 1

    comparison = await client.get(f"/api/v1/scans/{scan['id']}/compare", headers=headers)
    assert comparison.status_code == 200
    assert "persistent_count" in comparison.json()

    findings = await client.get("/api/v1/findings?severity=critical", headers=headers)
    assert findings.status_code == 200
    finding = findings.json()["items"][0]

    updated = await client.patch(
        f"/api/v1/findings/{finding['id']}",
        headers=headers,
        json={
            "status": "accepted_risk",
            "accepted_reason": "Documented compensating control for demo coverage.",
            "remediation_notes": "Escalated to service owner for scheduled upgrade.",
        },
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "accepted_risk"


async def test_ci_simulation_returns_policy_gate_result(client):
    headers = await login_headers(client, email="analyst@securegate.dev", password="Analyst123!")
    projects = await client.get("/api/v1/projects", headers=headers)
    project_id = projects.json()["items"][0]["id"]

    response = await client.post(
        "/api/v1/ci/simulate",
        headers=headers,
        json={"project_id": project_id, "branch": "refs/heads/main", "commit_sha": "demo-ci"},
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body["stages"]) >= 5
    assert body["policy_result"] in {"pass", "fail", "advisory"}
