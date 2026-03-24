import { expect, test } from "@playwright/test";


const authSession = {
  access_token: "demo-token",
  token_type: "bearer",
  user: {
    id: "user-2",
    email: "analyst@securegate.dev",
    full_name: "Jordan Patel",
    role: "analyst",
    team: "Platform Security",
    is_active: true,
  },
};

test("renders finding details and remediation workflow", async ({ page }) => {
  await page.addInitScript(([key, value]) => {
    window.localStorage.setItem(key, JSON.stringify(value));
    window.localStorage.setItem("securegate-theme", "dark");
  }, ["securegate-session", authSession]);

  await page.route("**/api/v1/auth/me", async (route) => {
    await route.fulfill({ json: authSession.user });
  });

  await page.route("**/api/v1/projects", async (route) => {
    await route.fulfill({
      json: {
        items: [
          {
            id: "project-1",
            name: "Checkout Core",
            slug: "checkout-core",
            description: "Payments service",
            repo_url: "https://github.com/example/checkout-core",
            repository_path: null,
            default_branch: "main",
            language: "Python",
            package_manager: "pip",
            image_ref: "ghcr.io/example/checkout-core:1.9.2",
            owner_team: "Payments Security",
            environment: "production",
            tier: "tier-0",
            tags: ["payments", "pci"],
            policy_id: "policy-1",
            policy_name: "Production Release Gate",
            open_findings: 8,
            critical_findings: 1,
            risk_score: 82,
            latest_scan_id: "scan-1",
            latest_scan_status: "completed",
            latest_policy_result: "fail",
            latest_scan_at: "2026-03-19T09:00:00Z",
          },
        ],
        total: 1,
      },
    });
  });

  await page.route("**/api/v1/findings**", async (route) => {
    await route.fulfill({
      json: {
        items: [
          {
            id: "finding-1",
            project_id: "project-1",
            scan_run_id: "scan-1",
            project_name: "Checkout Core",
            fingerprint: "fp-1",
            title: "Hardcoded Stripe key in test bootstrap",
            description: "A live-looking secret is embedded in a helper used during checkout smoke tests.",
            severity: "critical",
            category: "secret",
            scanner: "secret-scanner",
            rule_id: "secret.stripe",
            status: "open",
            file_path: "tests/bootstrap.py",
            line_start: 14,
            line_end: 14,
            package_name: null,
            package_version: null,
            fix_version: null,
            cve: null,
            cvss_score: null,
            epss_score: null,
            is_reachable: true,
            remediation: "Rotate the key, move secrets to Vault, and remove test fixtures that resemble live credentials.",
            remediation_notes: "",
            accepted_reason: null,
            evidence: "stripe_live_***",
            first_seen_at: "2026-03-18T09:00:00Z",
            last_seen_at: "2026-03-19T09:00:00Z",
            owner: null,
          },
        ],
        total: 1,
      },
    });
  });

  await page.route("**/api/v1/auth/users", async (route) => {
    await route.fulfill({
      json: {
        items: [authSession.user],
        total: 1,
      },
    });
  });

  await page.goto("/findings");

  await expect(page.getByRole("table").getByText("Hardcoded Stripe key in test bootstrap")).toBeVisible();
  await page.getByRole("row").filter({ hasText: "Hardcoded Stripe key in test bootstrap" }).click();
  await expect(page.getByRole("heading", { name: "Hardcoded Stripe key in test bootstrap" })).toBeVisible();
  await expect(page.getByText("Recommended Remediation")).toBeVisible();
  await expect(page.getByRole("button", { name: "Update finding" })).toBeVisible();
});
