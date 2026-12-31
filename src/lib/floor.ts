import type { FloorObject, SeatTable, TableShape } from "./data";

/**
 * The room as a place with a size of its own. Tables are drawn at one size,
 * whatever the wedding's, and the floor grows to hold them; the screen is a
 * window on it (SeatingRoom). Sizes are in px at 100%, where a chair is a
 * thumb wide. Places are saved as a share of the floor, so when it grows
 * every table keeps its place in the room, with a little more air around it.
 */
export type Size = { w: number; h: number };

/** the smallest room; the widths and depths of a stage or a bar are shares of this one */
export const ROOM: Size = { w: 1200, h: 860 };
export const SEAT = 32;

export function tableSize(t: Pick<SeatTable, "shape" | "capacity">): Size {
  if (t.shape === "round") { const s = t.capacity > 12 ? 172 : t.capacity > 8 ? 132 : 116; return { w: s, h: s }; }
  if (t.shape === "head") return { w: Math.max(280, t.capacity * 46), h: 70 };
  if (t.shape === "rect") return { w: Math.max(250, Math.ceil(t.capacity / 2) * 66), h: 70 };
  return { w: 150, h: 76 };
}

/** half the width and depth a table takes with its chairs around it */
export function tableReach(t: Pick<SeatTable, "shape" | "capacity">): { hw: number; hh: number } {
  const z = tableSize(t);
  const ring = t.shape === "round" ? 16 + SEAT : t.shape === "sweetheart" ? 0 : SEAT + 4;
  return { hw: z.w / 2 + (t.shape === "round" ? ring : 0), hh: z.h / 2 + ring };
}

/** a room object's size in this room, as shares of it: a stage doesn't grow with the guest list */
export const objectIn = (o: Size, room: Size): Size => ({ w: (o.w * ROOM.w) / room.w, h: (o.h * ROOM.h) / room.h });

/**
 * How big the floor is: a good two times what stands on it, so there is room
 * to walk, and never under the smallest. It grows in steps, so adding one table
 * doesn't shift the whole room each time.
 */
export function roomSize(tables: Pick<SeatTable, "shape" | "capacity">[], objects: Size[]): Size {
  const base = ROOM.w * ROOM.h;
  const need = tables.reduce((n, t) => { const r = tableReach(t); return n + (r.hw * 2 + 8) * (r.hh * 2 + 8); }, 0)
    + objects.reduce((n, o) => n + (o.w / 100) * (o.h / 100) * base, 0);
  const k = Math.max(1, Math.ceil(Math.sqrt(need / 0.45 / base) * 10 - 1e-6) / 10);
  return { w: Math.round(ROOM.w * k), h: Math.round(ROOM.h * k) };
}

/**
 * Where a new thing goes: in line with the round tables while their rows
 * have a clear place, then in rows of its own, then anywhere clear, nearest the top. Never on a table,
 * a chair, the stage or the bar while the floor has space, and it does: the
 * room given is the one that already counts the new table.
 */
export function freeSpot(size: Size, tables: Pick<SeatTable, "shape" | "capacity" | "x" | "y">[], objects: FloorObject[], room: Size = ROOM, round = false): { x: number; y: number } {
  const W = (px: number) => (px / room.w) * 100, H = (px: number) => (px / room.h) * 100;
  const hw = W(size.w / 2), hh = H(size.h / 2);
  const boxes = [
    ...tables.map((t) => { const r = tableReach(t); return { x: t.x, y: t.y, hw: W(r.hw), hh: H(r.hh), r: round && t.shape === "round" ? r.hw + size.w / 2 : 0 }; }),
    ...objects.map((o) => { const s = objectIn(o, room); return { x: o.x, y: o.y, hw: s.w / 2, hh: s.h / 2, r: 0 }; }),
  ];
  const airX = W(8), airY = H(8);
  // two round tables fit closer corner to corner than their squares would
  const clear = (x: number, y: number) => boxes.every((b) => (b.r > 0 && Math.hypot(((b.x - x) / 100) * room.w, ((b.y - y) / 100) * room.h) >= b.r + 8) || Math.abs(b.x - x) >= b.hw + hw + airX || Math.abs(b.y - y) >= b.hh + hh + airY);
  const span = (half: number, step: number) => { const at: number[] = []; for (let v = half + 1; v <= 99 - half; v += step) at.push(Math.round(v * 100) / 100); return at; };
  // first along the rows the couple already has
  if (round) for (const y of [...new Set(tables.filter((t) => t.shape === "round").map((t) => t.y))].sort((a, b) => a - b)) {
    if (y < hh || y > 100 - hh) continue;
    for (const x of span(hw, 0.5)) if (clear(x, y)) return { x, y };
  }
  for (const [sx, sy] of [[hw * 2 + airX * 2, hh * 2 + airY * 2], [1, 1]]) {
    for (const y of span(hh, sy)) for (const x of span(hw, sx)) if (clear(x, y)) return { x, y };
  }
  // nowhere clear: the place furthest from everything, never on top of a table
  let best = { x: 50, y: 50 }, most = -1;
  for (const y of span(hh, 2)) for (const x of span(hw, 2)) {
    const gap = Math.min(...boxes.map((b) => Math.max(Math.abs(b.x - x) / (b.hw + hw), Math.abs(b.y - y) / (b.hh + hh))));
    if (gap > most) { most = gap; best = { x, y }; }
  }
  return best;
}

/** new tables of one shape, each in a clear place of the room they make together */
export function newTables(count: number, shape: TableShape, tables: SeatTable[], objects: FloorObject[], name: (n: number) => string): SeatTable[] {
  const capacity = shape === "sweetheart" ? 2 : 8, r = tableReach({ shape, capacity }), out: SeatTable[] = [];
  const room = roomSize([...tables, ...Array.from({ length: count }, () => ({ shape, capacity }))], objects);
  const n = tables.filter((x) => x.shape === "round" || x.shape === "rect").length;
  for (let i = 0; i < count; i++) {
    out.push({ id: `t-${Date.now()}-${i}`, name: name(n + i + 1), shape, capacity, ...freeSpot({ w: r.hw * 2, h: r.hh * 2 }, [...tables, ...out], objects, room, shape === "round") });
  }
  return out;
}
