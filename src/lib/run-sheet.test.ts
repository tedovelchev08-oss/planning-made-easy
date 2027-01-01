import { describe, expect, it } from "vitest";
import { allPayments, vendorKinds, seedVendors, VENDOR_CATEGORIES, type RunStep, type Vendor } from "./data";
import { hourOf, inOrder, runText, usualDay } from "./runSheet";
import { rowToWedding, weddingToRow } from "./api";
import type { WeddingRow } from "./db-types";

const step = (time: string, title: string, over: Partial<RunStep> = {}): RunStep => ({ id: title, time, title, place: "", who: "", ...over });
const vendor = (over: Partial<Vendor>): Vendor => ({ ...seedVendors[0], payments: [], ...over });
const say = (k: string) => k;
let n = 0; const id = () => `s${n++}`;

// first in the file: what has been read decides what is sent
describe("the wedding's row", () => {
  it("names the new column only once the database is known to have it", () => {
    const row = { names: "A & B", partner_a: "A", partner_b: "B", date: "2027-06-12T14:00:00Z", venue: "", location: "", timezone: "UTC", locale: "en-US", currency: "EUR", slug: "a-b" } as WeddingRow;
    const w = rowToWedding(row);
    expect(w).not.toHaveProperty("runSheet");
    expect(weddingToRow(w)).not.toHaveProperty("run_sheet");
    expect(rowToWedding({ ...row, run_sheet: [step("09:00", "Hair")] }).runSheet).toHaveLength(1);
    expect(weddingToRow(w)).toHaveProperty("run_sheet", []);
  });
});

describe("the day, hour by hour", () => {
  it("keeps one in the morning after midnight's dancing, and no hour at the end", () => {
    expect(inOrder([step("01:30", "coach"), step("", "sometime"), step("21:00", "dance"), step("08:00", "hair")]).map((s) => s.title)).toEqual(["hair", "dance", "coach", "sometime"]);
  });
  it("is built around the hours on the invitation, with whoever is booked", () => {
    const day = usualDay([{ time: "17:00", title: "Vows", venue: "The lawn" }, { time: "00:30", title: "Chips" }, { title: "no hour" }], [vendor({ category: "Photographer", company: "Aria", status: "Booked" }), vendor({ category: "Beauty", company: "Maybe", status: "Proposal" })], say, id);
    expect(day.find((s) => s.title === "Vows")).toMatchObject({ time: "17:00", place: "The lawn" });
    expect(day.find((s) => s.title === "dy.u.photos")).toMatchObject({ time: "14:00", who: "Aria" });
    expect(day.find((s) => s.title === "dy.u.hair")).toMatchObject({ time: "11:00", who: "" });
    expect(day[day.length - 1].title).toBe("Chips");
    expect(day.some((s) => s.title === "dy.u.ceremony")).toBe(false);
  });
  it("gives a usual day when the invitation has no hours", () => {
    const day = usualDay(undefined, [], say, id);
    expect(day.find((s) => s.title === "dy.u.ceremony")!.time).toBe("16:00");
    expect(new Set(day.map((s) => s.id)).size).toBe(day.length);
  });
  it("reads as a message", () => {
    expect(hourOf("16:30", "de-DE")).toBe("16:30");
    expect(hourOf("16:30", "en-US")).toMatch(/^4:30\sPM$/);
    expect(runText("A & B", [step("17:00", "Vows", { place: "Lawn", who: "Ben" })], "de-DE")).toBe("A & B\n\n17:00  Vows · Lawn · Ben");
  });
});

describe("vendors", () => {
  it("lists what's due first, then what's paid, and only for the ones booked", () => {
    const p = (label: string, due: string, paid = false) => ({ label, due, paid, amount: 1 });
    const list = allPayments([vendor({ id: "a", payments: [p("late", "2027-03-01"), p("old", "2026-01-01", true)] }), vendor({ id: "b", payments: [p("soon", "2027-02-01"), p("whenever", "")] }), vendor({ id: "c", status: "Proposal", payments: [p("no", "2026-01-01")] })]);
    expect(list.map((x) => x.payment.label)).toEqual(["soon", "late", "whenever", "old"]);
    expect(list[1]).toMatchObject({ index: 0, vendor: { id: "a" } });
  });
  it("offers the couple's own kinds after ours, once each", () => {
    expect(vendorKinds([vendor({ category: "Fireworks" }), vendor({ category: "Fireworks" }), vendor({ category: "Venue" })])).toEqual([...VENDOR_CATEGORIES, "Fireworks"]);
  });
});
