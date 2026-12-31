import { afterEach, describe, expect, it } from "vitest";
import type { Guest, SeatTable } from "./data";
import { chairs, freeChairs, seatGuests, seatingManifest } from "./seating";
import { configureFormat, fmtDate, fmtDateShort } from "./format";
import { csvSeparator, parseCsvLine } from "./csv";
import { putBack } from "./storeData";
import { mergeUnder, bucketOf, emptyQueue } from "./syncQueue";

const guest = (id: string, over: Partial<Guest> = {}): Guest => ({
  id, name: id, party: "A", rsvp: "confirmed", meal: null, table: null, seat: null, plusOneOf: null, dietary: null, notes: "", ...over,
});
const table = (id: string, capacity = 3, shape: SeatTable["shape"] = "round"): SeatTable => ({ id, name: id, shape, capacity, x: 50, y: 50 });

describe("chairs", () => {
  it("shows a guest whose table was picked from a list, in the first free chair", () => {
    const at = chairs(table("t"), [guest("a", { table: "t", seat: 0 }), guest("b", { table: "t" })]);
    expect(at.map((g) => g?.id)).toEqual(["a", "b", undefined]);
  });
  it("gives two guests with the same number a chair each", () => {
    const at = chairs(table("t"), [guest("a", { table: "t", seat: 1 }), guest("b", { table: "t", seat: 1 })]);
    expect(at.map((g) => g?.id)).toEqual(["b", "a", undefined]);
  });
  it("frees the chair of someone who can't come", () => {
    const all = [guest("a", { table: "t", seat: 0, rsvp: "declined" })];
    expect(freeChairs(table("t"), all)).toEqual([0, 1, 2]);
    const m = seatingManifest([table("t")], [{ ...all[0], dietary: "Vegan" }]);
    expect(m.tables[0].seated).toEqual([]);
    expect(m.dietary).toEqual([]);
  });
});

describe("seatGuests", () => {
  it("never seats more guests than there are chairs, and says how many are left", () => {
    const all = [guest("x", { table: "t", seat: 1 }), guest("a"), guest("b"), guest("c")];
    const r = seatGuests(all, [table("t")], ["a", "b", "c"], "t");
    expect(r.guests.map((g) => g.seat)).toEqual([1, 0, 2, null]);
    expect(r.left).toBe(1);
  });
  it("doesn't seat guests at the couple's own table", () => {
    expect(seatGuests([guest("a")], [table("t", 2, "sweetheart")], ["a"], "t").left).toBe(1);
  });
});

describe("a bare day is the same day in every timezone", () => {
  afterEach(() => configureFormat({}));
  it.each(["America/New_York", "Asia/Tokyo", "Pacific/Auckland"])("%s", (timeZone) => {
    configureFormat({ locale: "en-US", timeZone });
    expect(fmtDateShort("2027-01-03")).toBe("Jan 3, 2027");
    expect(fmtDate("2027-01-03", { day: "numeric", month: "long" })).toBe("January 3");
  });
  it("a moment still follows the wedding's timezone", () => {
    configureFormat({ locale: "en-US", timeZone: "America/New_York" });
    expect(fmtDateShort("2027-01-03T02:00:00Z")).toBe("Jan 2, 2027");
  });
});

describe("guest lists saved by Excel in Europe", () => {
  it("are split at the semicolon, commas inside a field left alone", () => {
    const header = "name;party;notes";
    expect(csvSeparator(header)).toBe(";");
    expect(parseCsvLine("Ana Petrova;A;aunt, front row", csvSeparator(header))).toEqual(["Ana Petrova", "A", "aunt, front row"]);
    expect(csvSeparator("name,party,notes")).toBe(",");
  });
});

describe("undo", () => {
  const rows = (...ids: string[]) => ids.map((id) => ({ id }));
  it("puts rows back where they stood, keeping what was added since", () => {
    expect(putBack(rows("a", "d", "new"), rows("a", "b", "c", "d"), new Set(["b", "c"])).map((r) => r.id)).toEqual(["a", "b", "c", "d", "new"]);
    expect(putBack(rows("b"), rows("a", "b"), new Set(["a"])).map((r) => r.id)).toEqual(["a", "b"]);
  });
  it("wins over a removal whose save failed", () => {
    const live = emptyQueue(), failed = emptyQueue();
    bucketOf(live, "guests").upserts.set("g", {});
    bucketOf(failed, "guests").deletes.add("g");
    mergeUnder(live, failed);
    expect(live.get("guests")!.deletes.size).toBe(0);
  });
});
