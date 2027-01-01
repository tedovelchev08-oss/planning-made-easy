import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { rowToTable, rowToVenueObject, rowToWedding, tableToRow, venueObjectToRow, weddingToRow } from "./api";
import { seedTables, seedVenueObjects, type FloorObject, type FloorObjectKind, type SeatTable } from "./data";
import type { WeddingRow } from "./db-types";
import { M, ROOM, SIZES, asSaved, chairSpots, mostAt, pushApart, roomSize, tableForm, tableReach, thingForm, touching } from "./floor";
import { gripsOf, keptIn, placeOf, pulled, resized, type Item } from "./pulling";
import { PIECES, SMALL } from "./roomPieces";
import { LOOKS, readRoom, wholeRoom } from "./looks";
import { THINGS, THING_GROUPS } from "./things";

const table = (over: Partial<SeatTable> = {}): SeatTable => ({ id: "a", name: "Table 1", shape: "round", capacity: 8, x: 50, y: 50, ...over });
const thing = (kind: FloorObjectKind, over: Partial<FloorObject> = {}): FloorObject => ({ id: "o", kind, label: "", x: 50, y: 50, ...asSaved(THINGS[kind].w, THINGS[kind].h), ...over });
const o = { room: wholeRoom("hall"), floor: ROOM, s: M };
const shapes = Object.keys(SIZES) as SeatTable["shape"][];

// first in the file: what has been read decides what is sent
describe("the room in the database", () => {
  const row = { names: "A & B", partner_a: "A", partner_b: "B", date: "2027-06-12T14:00:00Z", venue: "", location: "", timezone: "UTC", locale: "en-US", currency: "EUR", slug: "a-b" } as WeddingRow;
  it("names the new columns only once the database is known to have them", () => {
    const w = rowToWedding(row), t = table({ angle: 45, look: "lawn" });
    expect(weddingToRow(w)).not.toHaveProperty("room");
    expect(tableToRow(t, "w", 0)).not.toHaveProperty("angle");
    expect(rowToWedding({ ...row, room: null }).room).toBeUndefined();
    expect(weddingToRow({ ...w, room: wholeRoom("barn") })).toMatchObject({ room: wholeRoom("barn") });
    expect(tableToRow(t, "w", 0)).toMatchObject({ angle: 45, look: "lawn" });
    expect(venueObjectToRow(thing("piano"), "w", 0)).toMatchObject({ angle: 0, look: null });
  });
  it("comes back as it was", () => {
    const t = table({ angle: 30, look: "barn" });
    expect(rowToTable({ ...t, skin: null })).toMatchObject({ angle: 30, look: "barn" });
    expect(rowToTable({ ...table(), look: "castle" })).not.toHaveProperty("look");
    expect(rowToVenueObject({ ...thing("dance"), angle: 90, look: "hall" })).toMatchObject({ angle: 90, look: "hall" });
    expect(readRoom({ ...wholeRoom("hall"), chair: "throne" })).toBeUndefined();
    expect(readRoom(["barn"])).toBeUndefined();
  });
});

describe("tables", () => {
  it("have a chair for everyone, none in another and none in the table, in every size", () => {
    for (const shape of shapes) for (let n = shape === "sweetheart" ? 2 : 1; n <= mostAt(shape); n++) for (const angle of [0, 30, 90]) {
      const spots = chairSpots({ shape, capacity: n, angle });
      expect(spots).toHaveLength(n);
      spots.forEach((a, i) => spots.slice(i + 1).forEach((b) => expect(Math.hypot(a.x - b.x, a.y - b.y), `${shape} ${n}`).toBeGreaterThan(0.45)));
      const f = tableForm({ shape, capacity: n }), r = (-angle * Math.PI) / 180;
      for (const p of spots) {
        const x = p.x * Math.cos(r) - p.y * Math.sin(r), y = p.x * Math.sin(r) + p.y * Math.cos(r);
        expect(shape === "round" ? Math.hypot(x, y) > f.w / 2 : Math.abs(x) > f.w / 2 || Math.abs(y) > f.h / 2, `${shape} ${n}`).toBe(true);
      }
    }
  });
  it("have a picture in every room and size, and so does everything else", () => {
    const names = new Set<string>();
    for (const l of LOOKS) {
      names.add(`${l}-chair`);
      for (const s of shapes) for (const n of SIZES[s]) names.add(`${l}-${s === "rect" ? "long" : s === "sweetheart" ? "head" : s}-${n}`);
    }
    for (const [kind, k] of Object.entries(THINGS)) {
      if (k.way === "long") k.ns!.forEach((n) => names.add(`${kind}-${n}`));
      if (k.way === "free") names.add(kind);
    }
    expect([...names].filter((n) => !PIECES[n] || !existsSync(`public/room/${n}.webp`))).toEqual([]);
    const offered = THING_GROUPS.flatMap((g) => g.kinds);
    expect(new Set(offered).size).toBe(Object.keys(THINGS).length);
    expect(offered.filter((k) => !["dance", "rows", "entrance"].includes(k) && !SMALL.includes(k))).toEqual([]);
    for (const l of LOOKS) for (const s of [...shapes, "rows"]) expect(SMALL).toContain(`${l}-${s}`);
  });
  it("seated at an older long top table keep their chairs", () => {
    expect(tableForm({ shape: "head", capacity: 16 })).toMatchObject({ as: "rect", n: 16 });
  });
});

describe("pulling", () => {
  const grip = (i: Item, does: string, n = 0) => gripsOf(i, o.room, o.s, ROOM).filter((g) => g.does === does)[n];
  it("makes a long table longer while its other end stays", () => {
    const t = table({ shape: "rect", capacity: 8 }), i = { table: t }, g = grip(i, "end", 1);
    const next = pulled(i, g, g.x + 1.5, g.y, o).table!;
    expect(next.capacity).toBe(12);
    const left = (x: SeatTable) => ((x.x / 100) * ROOM.w) / M - tableForm(x).w / 2;
    expect(left(next)).toBeCloseTo(left(t), 1);
  });
  it("never makes a table too small for who sits there, however far", () => {
    const i = { table: table({ capacity: 12 }) }, g = grip(i, "all", 3);
    expect(pulled(i, g, -9, -9, { ...o, seated: 9 }).table!.capacity).toBe(10);
    expect(pulled(i, g, -9, -9, o).table!.capacity).toBe(6);
    expect(pulled(i, g, 9, 9, o).table!.capacity).toBe(16);
  });
  it("turns in steps, and straight when nearly so", () => {
    const i = { table: table({ shape: "rect" }) }, g = grip(i, "turn");
    expect(placeOf(pulled(i, g, 1, 0, o)).angle).toBe(90);
    expect(placeOf(pulled(i, g, 1, 0.05, o)).angle).toBe(90);
    expect(placeOf(pulled(i, g, 1, -1, o)).angle).toBe(45);
  });
  it("gives a dance floor any size and a bar the lengths there are", () => {
    const d = { thing: thing("dance") }, bar = { thing: thing("bar") };
    const wide = thingForm(pulled(d, grip(d, "side", 2), 4, 0, o).thing!);
    expect(wide.w).toBeGreaterThan(5.5);
    expect(wide.h).toBeCloseTo(5, 1);
    expect(thingForm(pulled(bar, grip(bar, "end", 1), 3, 0, o).thing!).n).toBe(48);
  });
  it("keeps everything on the floor, whatever is pulled where", () => {
    const all: Item[] = [...shapes.map((shape) => ({ table: table({ shape, capacity: SIZES[shape][0], x: 92, y: 90, angle: 30 }) })), ...(Object.keys(THINGS) as FloorObjectKind[]).map((k) => ({ thing: thing(k, { x: 8, y: 6, angle: 75 }) }))];
    for (const i of all) for (const g of gripsOf(i, o.room, o.s, ROOM)) for (const [x, y] of [[9, 9], [-9, 4], [0, 0], [0.5, -9]]) {
      const p = placeOf(pulled(i, g, x, y, o));
      for (const v of [p.x, p.y]) { expect(v).toBeGreaterThanOrEqual(0); expect(v).toBeLessThanOrEqual(100); }
      expect(p.angle ?? 0).toBeLessThan(360);
    }
  });
  it("works with the keyboard too, one size at a time", () => {
    expect(resized({ table: table() }, 1, o).table!.capacity).toBe(10);
    expect(resized({ table: table() }, -1, { ...o, seated: 7 }).table!.capacity).toBe(8);
    for (const kind of Object.keys(THINGS) as FloorObjectKind[]) {
      const was = thingForm(thing(kind)), now = thingForm(resized({ thing: thing(kind) }, 1, o).thing!);
      expect(now.w * now.h, kind).toBeGreaterThan(was.w * was.h);
    }
  });
  it("a saved size is the same size when it is read", () => {
    for (const kind of Object.keys(THINGS) as FloorObjectKind[]) {
      const f = thingForm(keptIn({ thing: thing(kind) }, o.room, ROOM).thing), k = THINGS[kind];
      expect(Math.abs(f.w - k.w), kind).toBeLessThan(0.02);
      expect(Math.abs(f.h - k.h), kind).toBeLessThan(0.02);
    }
  });
});

describe("what touches what", () => {
  const box = (x: number, y: number, angle = 0) => ({ x, y, hw: 100, hh: 20, angle });
  it("knows a turned table from the box around it", () => {
    // side by side on the slant: their boxes overlap, they don't
    expect(pushApart(box(0, 0, 45), box(60, -60, 45), 6)).toBeNull();
    expect(pushApart(box(0, 0, 45), box(20, -20, 45), 6)).not.toBeNull();
  });
  it("pushes far enough, and no further", () => {
    for (const [a, b] of [[box(0, 0, 30), box(50, 10, 80)], [{ ...box(0, 0), hw: 50, hh: 50, round: true }, box(70, 30, 20)]]) {
      const out = pushApart(a, b, 6)!, moved = { ...b, x: b.x + out.x, y: b.y + out.y };
      expect(pushApart(a, moved, 5.5)).toBeNull();
      expect(pushApart(a, moved, 6.5)).not.toBeNull();
    }
  });
  it("finds nothing wrong with the demo's room, and a piano in a table", () => {
    const room = roomSize(seedTables, seedVenueObjects);
    expect([...touching(seedTables, seedVenueObjects, room)]).toEqual([]);
    const t = seedTables.find((x) => x.shape === "round")!;
    expect([...touching(seedTables, [thing("piano", { x: t.x, y: t.y })], room)].sort()).toEqual([t.id, "o"].sort());
    // a dance floor lies under the tables, and a parasol hangs over them
    expect(touching(seedTables, [thing("dance", { x: t.x, y: t.y }), thing("parasol", { id: "p", x: t.x, y: t.y })], room).size).toBe(0);
  });
  it("a turned table takes as much of the room as it needs", () => {
    const straight = tableReach({ shape: "rect", capacity: 12 }), on = tableReach({ shape: "rect", capacity: 12, angle: 90 });
    expect(on.hw).toBeCloseTo(straight.hh);
    expect(on.hh).toBeCloseTo(straight.hw);
  });
});
