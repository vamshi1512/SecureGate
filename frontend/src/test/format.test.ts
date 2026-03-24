import { describe, expect, it } from "vitest";

import { formatCompactNumber, formatDateTime, formatPercent } from "@/lib/format";

describe("format helpers", () => {
  it("formats compact numbers", () => {
    expect(formatCompactNumber(1200)).toContain("1.2");
  });

  it("formats percentages without decimals", () => {
    expect(formatPercent(83.4)).toBe("83%");
  });

  it("formats timestamps for operator views", () => {
    expect(formatDateTime("2026-03-19T09:00:00Z")).toContain("Mar");
  });
});
