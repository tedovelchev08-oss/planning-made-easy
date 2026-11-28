import { describe, it, expect } from "vitest";
import { plainFromHash } from "./legacyHash";

describe("old /#/ links", () => {
  it("become plain paths, keeping the guest's link intact", () => {
    expect(plainFromHash("#/invite?token=0b3c9a1e-1111-4111-8111-111111111111&src=whatsapp"))
      .toBe("/invite?token=0b3c9a1e-1111-4111-8111-111111111111&src=whatsapp");
    expect(plainFromHash("#/planner/seating")).toBe("/planner/seating");
    expect(plainFromHash("#/")).toBe("/");
  });

  it("leave the sign-in links Supabase sends back alone", () => {
    expect(plainFromHash("#access_token=abc&type=recovery")).toBeNull();
    expect(plainFromHash("#error_code=otp_expired")).toBeNull();
    expect(plainFromHash("")).toBeNull();
  });
});
