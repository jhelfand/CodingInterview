import { describe, expect, it } from "vitest";
import { MAX_COMMENT, validateComment } from "../src/feedback";

describe("validateComment", () => {
  it("requires a reason", () => {
    expect(validateComment("   ")).not.toBeNull();
  });
  it("accepts a normal comment", () => {
    expect(validateComment("Known payroll batch")).toBeNull();
  });
  it("rejects overly long comments", () => {
    expect(validateComment("x".repeat(MAX_COMMENT + 1))).not.toBeNull();
  });
});
