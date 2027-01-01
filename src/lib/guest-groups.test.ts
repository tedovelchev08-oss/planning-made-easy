import { describe, expect, it } from "vitest";
import type { Guest, SeatTable } from "./data";
import { companions, familyOf, keptApart, seatingNotes, setApart } from "./seating";
import { dishes, mealName, renameDishes } from "./menu";
import { guestToRow, rowToGuest } from "./api";

const guest = (id: string, over: Partial<Guest> = {}): Guest => ({
  id, name: id, party: "A", rsvp: "confirmed", meal: null, table: null, seat: null, plusOneOf: null, dietary: null, notes: "", ...over,
});
const table = (id: string): SeatTable => ({ id, name: id, shape: "round", capacity: 8, x: 50, y: 50 });

// first in the file: what has been read decides what is sent
describe("a guest's row", () => {
  it("names the new columns only once the database is known to have them", () => {
    const W = "00000000-0000-4000-8000-000000000001";
    const row = guestToRow(guest("a"), W, 0);
    expect(row).not.toHaveProperty("household");
    expect(rowToGuest(row)).not.toHaveProperty("household");
    expect(guestToRow(guest("a"), W, 0)).not.toHaveProperty("apart");
    expect(rowToGuest({ ...row, household: "Shah", apart: ["b"] })).toMatchObject({ household: "Shah", apart: ["b"] });
    expect(guestToRow(guest("a"), W, 0)).toMatchObject({ household: null, apart: [] });
  });
});

describe("families", () => {
  const all = [guest("a", { household: "Shah" }), guest("b", { household: " shah " }), guest("c", { plusOneOf: "a" }), guest("d")];
  it("counts a plus-one with their host's", () => {
    expect(familyOf(all[2], all)).toBe("Shah");
    expect(companions(all[1], all).map((g) => g.id)).toEqual(["a", "c"]);
    expect(companions(all[3], all)).toEqual([]);
  });
  it("notes a family at more than one table", () => {
    const seated = all.map((g, i) => ({ ...g, table: i ? "t2" : "t1" }));
    expect(seatingNotes([table("t1"), table("t2")], seated).split).toMatchObject([{ family: "Shah", tables: [{ id: "t1" }, { id: "t2" }] }]);
  });
});

describe("who sits apart", () => {
  const all = [guest("a", { apart: ["b"], table: "t" }), guest("b", { table: "t" }), guest("c", { table: "t" })];
  it("reads both ways, and is noted once", () => {
    expect(keptApart(all[1], all).map((g) => g.id)).toEqual(["a"]);
    expect(seatingNotes([table("t")], all).clashes.map((c) => [c.a.id, c.b.id])).toEqual([["a", "b"]]);
  });
  it("taken off on either side, it's gone", () => {
    const after = setApart(all, "b", []);
    expect(keptApart(after[0], after)).toEqual([]);
    expect(seatingNotes([table("t")], after).clashes).toEqual([]);
  });
});

describe("the menu", () => {
  const t = (k: string) => `[${k}]`;
  it("shows a couple's dish as written and keeps one a guest already has", () => {
    expect(mealName("Lamb", t)).toBe("Lamb");
    expect(mealName("Sea Bass", t)).toBe("[meal.1]");
    expect(mealName(null, t)).toBe("");
    expect(dishes({ invitation: { designData: { menu: ["Lamb"] } }, guests: [guest("a", { meal: "Trout" }), guest("b", { meal: "Lamb" })] })).toEqual(["Lamb", "Trout"]);
  });
  it("renames a dish for everyone, two swapped names included", () => {
    const g = [guest("a", { meal: "Lamb" }), guest("b", { meal: "Bass" }), guest("c")];
    expect(renameDishes(g, [{ was: "Lamb", now: "Bass" }, { was: "Bass", now: "Lamb" }]).map((x) => x.meal)).toEqual(["Bass", "Lamb", null]);
    expect(renameDishes(g, [{ was: "Lamb", now: "" }])[0].meal).toBe("Lamb");
  });
});
