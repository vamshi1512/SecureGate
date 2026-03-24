import { expect, test } from "@playwright/test";

const authSession = {
  access_token: "demo-token",
  token_type: "bearer",
  user: {
    id: "user-1",
    email: "analyst@securegate.dev",
    full_name: "Jordan Patel",
    role: "analyst",
    team: "Platform Security",
    is_active: true,
  },
};

test("renders dashboard with mocked SecureGate data", async ({ page }) => {
  await page.addInitScript(([key, value]) => {
    window.localStorage.setItem(key, JSON.stringify(value));
    window.localStorage.setItem("securegate-theme", "dark");
  }, ["securegate-session", authSession]);

  await page.route("**/api/v1/auth/me", async (route) => {
    await route.fulfill({ json: authSession.user });
  });

  await page.route("**/api/v1/dashboard/overview", async (route) => {
    await route.fulfill({
      json: {
        metrics: [
          { label: "Open Findings", value: "42", delta: "6 critical", tone: "danger", hint: "Latest scan posture across all onboarded projects." },
          { label: "Policy Failures", value: "3", delta: "1 advisory", tone: "danger", hint: "Projects currently blocked by security policy." },
          { label: "Coverage", value: "100%", delta: "4/4 projects", tone: "info", hint: "Projects with completed seeded scans." },
          { label: "Accepted Risk", value: "1", delta: "Tracked explicitly", tone: "warning", hint: "Accepted exceptions remain visible to auditors and operators." },
        ],
        severity_breakdown: [
          { severity: "critical", count: 6 },
          { severity: "high", count: 10 },
          { severity: "medium", count: 14 },
          { severity: "low", count: 8 },
          { severity: "info", count: 4 },
        ],
        category_breakdown: [
          { category: "code", count: 12 },
          { category: "dependency", count: 9 },
          { category: "container", count: 8 },
          { category: "secret", count: 3 },
        ],
        trend: [
          { timestamp: "2026-03-12T00:00:00Z", critical: 3, high: 8, medium: 10, low: 5 },
          { timestamp: "2026-03-19T00:00:00Z", critical: 6, high: 10, medium: 14, low: 8 },
        ],
        vulnerable_projects: [
          {
            id: "proj-1",
            name: "Checkout Core",
            owner_team: "Payments Security",
            tier: "tier-0",
            risk_score: 88,
            open_findings: 14,
            critical_findings: 3,
            policy_result: "fail",
            latest_scan_at: "2026-03-19T09:00:00Z",
          },
        ],
        compliance_summary: [
          { label: "pass", count: 1 },
          { label: "fail", count: 2 },
          { label: "advisory", count: 1 },
        ],
        recent_scans: [
          {
            id: "scan-1",
            project_name: "Checkout Core",
            trigger: "manual",
            policy_result: "fail",
            status: "completed",
            queued_at: "2026-03-19T09:00:00Z",
            summary: { total_findings: 14, risk_score: 88 },
          },
        ],
      },
    });
  });

  await page.goto("/");
  await expect(page.getByRole("heading", { name: /portfolio-wide scanning/i })).toBeVisible();
  await expect(page.getByText("Most Vulnerable Projects")).toBeVisible();
  await expect(page.getByRole("table").getByText("Checkout Core")).toBeVisible();
});
