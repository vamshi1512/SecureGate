import { describe, expect, it } from "vitest";

import { findingUpdateSchema, parseTagInput, projectCreateSchema } from "@/lib/contracts";

describe("contracts", () => {
  it("accepts a valid project payload", () => {
    const result = projectCreateSchema.safeParse({
      name: "Checkout Core",
      description: "Seeded payments service",
      repo_url: "https://github.com/example/checkout-core",
      default_branch: "main",
      language: "Python",
      package_manager: "pip",
      owner_team: "Payments Security",
      environment: "production",
      tier: "tier-0",
      tags: ["payments", "pci"],
      policy_id: "policy-1",
    });

    expect(result.success).toBe(true);
  });

  it("rejects project payloads without a repository or image source", () => {
    const result = projectCreateSchema.safeParse({
      name: "Empty Asset",
      description: "",
      default_branch: "main",
      language: "Python",
      package_manager: "pip",
      owner_team: "Platform Security",
      environment: "production",
      tier: "tier-1",
      tags: [],
    });

    expect(result.success).toBe(false);
  });

  it("requires a reason when accepting risk", () => {
    const result = findingUpdateSchema.safeParse({
      status: "accepted_risk",
      remediation_notes: "Documented for audit.",
    });

    expect(result.success).toBe(false);
  });

  it("normalizes tag input for portfolio metadata", () => {
    expect(parseTagInput("Payments, Web App , Internal Tools")).toEqual(["payments", "web-app", "internal-tools"]);
  });
});
