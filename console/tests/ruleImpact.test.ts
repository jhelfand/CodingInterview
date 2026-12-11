import { describe, expect, it } from "vitest";
import { deltaLabel } from "../src/ruleImpact";

describe("deltaLabel", () => {
  it("signs increases and decreases", () => {
    expect(deltaLabel(4.3, 17.1)).toBe("+12.8");
    expect(deltaLabel(6.1, 5.4)).toBe("-0.7");
    expect(deltaLabel(2, 2)).toBe("0.0");
  });
});
