import { describe, expect, it } from "vitest";
import { formatMoney, formatRisk, riskBand, summarize, type QueueRow } from "../src/format";

describe("format helpers", () => {
  it("bands risk scores", () => {
    expect(riskBand(0.85)).toBe("high");
    expect(riskBand(0.5)).toBe("medium");
    expect(riskBand(0.1)).toBe("low");
  });

  it("formats risk and money", () => {
    expect(formatRisk(0.724)).toBe("72%");
    expect(formatMoney(12450)).toBe("$12,450.00");
  });

  it("summarizes the queue", () => {
    const rows = [
      { risk: 0.9, decision: "decline" },
      { risk: 0.5, decision: "review" },
    ] as QueueRow[];
    expect(summarize(rows)).toEqual({ count: 2, avgRisk: 0.7, declines: 1 });
  });
});
