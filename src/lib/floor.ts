import type { FloorObject, FloorObjectKind, SeatTable, TableShape } from "./data";
import { THINGS } from "./things";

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
/** px to a metre at 100%: a chair is as wide as SEAT */
export const M = 68;

/* ------------------------------ tables, in metres ------------------------------ */

const ROUND: Record<number, number> = { 6: 0.75, 8: 0.9, 10: 1.05, 12: 1.25, 14: 1.45, 16: 1.65 };
const SQUARE: Record<number, number> = { 4: 1, 8: 1.85, 12: 2.6 };
/** the sizes a table is made in, by its chairs */
export const SIZES: Record<TableShape, number[]> = {
  round: [6, 8, 10, 12, 14, 16], rect: [6, 8, 10, 12, 14, 16, 18, 20], square: [4, 8, 12], head: [2, 4, 6, 8, 10], sweetheart: [2],
};
export const mostAt = (shape: TableShape) => SIZES[shape][SIZES[shape].length - 1];
/** the smallest table of a shape with this many places */
export const sizeFor = (shape: TableShape, guests: number) => SIZES[shape].find((n) => n >= guests) ?? mostAt(shape);

type Tbl = Pick<SeatTable, "shape" | "capacity"> & { angle?: number };

/**
 * The table a plan asks for, as it is made: its places, and its width and
 * depth. An odd number of chairs stands at the next size up. A top table for
 * more than ten, from before it had chairs on one side only, is a long one.
 */
export function tableForm(t: Tbl): { as: TableShape; n: number; w: number; h: number } {
  const as = t.shape === "head" && t.capacity > mostAt("head") ? "rect" : t.shape, n = sizeFor(as, t.capacity);
  if (as === "round") return { as, n, w: ROUND[n] * 2, h: ROUND[n] * 2 };
  if (as === "square") return { as, n, w: SQUARE[n], h: SQUARE[n] };
  return as === "rect" ? { as, n, w: 0.375 * n + 0.24, h: 1.06 } : { as, n, w: 0.8 * n + 0.7, h: 0.86 };
}

const rad = (deg = 0) => (deg * Math.PI) / 180;
export const turned = (x: number, y: number, deg = 0): [number, number] => {
  const c = Math.cos(rad(deg)), s = Math.sin(rad(deg));
  return [x * c - y * s, x * s + y * c];
};

/** Where `count` chairs stand, in metres from the table's middle, each turned to face it. In the order seats are numbered. */
export function chairSpots(t: Tbl, count = t.capacity): { x: number; y: number; angle: number }[] {
  const { as, n, w } = tableForm(t), out: [number, number, number][] = [];
  const many = Math.max(n, count);
  /** chairs in a line, middle first when some of its places stay empty */
  const line = (k: number, step: number, y: number, turn: number, side = 0) => {
    for (let j = 0; j < k; j++) { const [x, d] = turned((j - (k - 1) / 2) * step, y, side); out.push([x, d, turn + side]); }
  };
  if (as === "round") {
    for (let j = 0; j < count; j++) {
      const a = ((Math.floor((j * many) / count) / many) * 360 - 90 + 360) % 360, r = w / 2 + 0.37;
      out.push([r * Math.cos(rad(a)), r * Math.sin(rad(a)), a - 90]);
    }
  } else if (as === "square") {
    const d = w / 2 + 0.31;
    for (let s = 0; s < 4; s++) { const k = Math.floor((count + 3 - s) / 4); line(k, Math.min(0.72, w / k), d, 0, s * 90); }
  } else if (as === "rect") {
    const top = Math.ceil(count / 2);
    line(top, Math.min(0.75, w / top), -0.84, 180);
    if (count > top) line(count - top, Math.min(0.75, w / (count - top)), 0.84, 0);
  } else if (count) line(count, Math.min(0.8, w / count), -0.78, 180);
  return out.map(([x, y, a]) => { const [X, Y] = turned(x, y, t.angle); return { x: X, y: Y, angle: (((a + (t.angle ?? 0)) % 360) + 360) % 360 }; });
}

/** how far it reaches from its middle with its chairs, turned straight, in metres: to the sides, up and down */
export function tableSpan(t: Tbl): { side: number; up: number; down: number } {
  const { as, w, h } = tableForm(t);
  if (as === "round") return { side: w / 2 + 0.62, up: w / 2 + 0.62, down: w / 2 + 0.62 };
  if (as === "square") return { side: w / 2 + 0.55, up: h / 2 + 0.55, down: h / 2 + 0.55 };
  if (as === "rect") return { side: w / 2 + 0.05, up: h / 2 + 0.58, down: h / 2 + 0.58 };
  return { side: w / 2 + 0.05, up: h / 2 + 0.62, down: h / 2 + 0.1 };
}

/** the straight box around something turned */
const around = (hw: number, hh: number, deg = 0) => {
  const s = Math.abs(Math.sin(rad(deg))), c = Math.abs(Math.cos(rad(deg)));
  return { hw: hw * c + hh * s, hh: hw * s + hh * c };
};

/** the table itself in px, without its chairs */
export function tableSize(t: Tbl): Size { const f = tableForm(t); return { w: f.w * M, h: f.h * M }; }

/** half the width and depth a table takes with its chairs around it, in px, as it is turned */
export function tableReach(t: Tbl): { hw: number; hh: number } {
  const s = tableSpan(t), hw = s.side * M, hh = Math.max(s.up, s.down) * M;
  return t.shape === "round" ? { hw, hh } : around(hw, hh, t.angle);
}

/* ------------------------------ everything else ------------------------------ */

export const CHAIR_ROW = { x: 0.55, y: 0.95 };
const nearest = (list: number[], x: number) => list.reduce((a, b) => (Math.abs(b - x) < Math.abs(a - x) ? b : a));
const within = (x: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, x));

/** A thing as it stands, in metres: saved sizes are shares of the smallest room, and most things come in certain sizes only. */
export function thingForm(o: Pick<FloorObject, "kind" | "w" | "h">): { w: number; h: number; n?: number; z?: number; cols?: number; rows?: number } {
  const k = THINGS[o.kind], w = ((o.w / 100) * ROOM.w) / M, h = ((o.h / 100) * ROOM.h) / M;
  if (!k || k.way === "flat") return { w, h };
  if (k.way === "long") { const n = nearest(k.ns!, w * 10); return { n, w: n / 10, h: k.h }; }
  if (k.way === "rows") {
    const cols = within(Math.round(w / CHAIR_ROW.x), 1, 20), rows = within(Math.round(h / CHAIR_ROW.y), 1, 14);
    return { cols, rows, w: cols * CHAIR_ROW.x, h: rows * CHAIR_ROW.y };
  }
  const z = within(Math.min(w / k.w, h / k.h), 0.5, 2);
  return { z, w: k.w * z, h: k.h * z };
}
/** metres, as a thing's size is saved */
export const asSaved = (w: number, h: number): Size => ({ w: Math.round(((w * M) / ROOM.w) * 1e4) / 100, h: Math.round(((h * M) / ROOM.h) * 1e4) / 100 });

/** a room object's size in this room, as shares of it: a stage doesn't grow with the guest list */
export const objectIn = (o: Size & { kind?: FloorObjectKind; angle?: number }, room: Size): Size => {
  const f = o.kind ? thingForm(o as FloorObject) : { w: ((o.w / 100) * ROOM.w) / M, h: ((o.h / 100) * ROOM.h) / M };
  const b = around(f.w * M, f.h * M, o.angle);
  return { w: (b.hw / room.w) * 100, h: (b.hh / room.h) * 100 };
};

/* ------------------------------ what touches what ------------------------------ */

/** something on the floor: its middle, half its sizes, and how it is turned; px */
export type Solid = { x: number; y: number; hw: number; hh: number; round?: boolean; angle?: number };

/** The shortest way to push b out of a, or nothing if they stand clear of each other by `gap`. */
export function pushApart(a: Solid, b: Solid, gap: number): { x: number; y: number } | null {
  const dx = b.x - a.x, dy = b.y - a.y, axes: [number, number][] = [];
  for (const s of [a, b]) if (!s.round) axes.push(turned(1, 0, s.angle), turned(0, 1, s.angle));
  // a round one also keeps off the other's nearest corner, or middle
  for (const [o, s, k] of [[a, b, 1], [b, a, -1]] as const) if (o.round) {
    const [lx, ly] = turned(dx * k, dy * k, -(s.angle ?? 0));
    // from the corner (or the middle) to the circle
    const cx = s.round ? 0 : within(-lx, -s.hw, s.hw), cy = s.round ? 0 : within(-ly, -s.hh, s.hh);
    const [vx, vy] = turned(-lx - cx, -ly - cy, s.angle ?? 0), d = Math.hypot(vx, vy);
    if (d > 0.01) axes.push([vx / d, vy / d]);
  }
  if (!axes.length) axes.push([1, 0]);
  const half = (s: Solid, [x, y]: [number, number]) => {
    if (s.round) return s.hw;
    const [ux, uy] = turned(1, 0, s.angle), [vx, vy] = turned(0, 1, s.angle);
    return s.hw * Math.abs(ux * x + uy * y) + s.hh * Math.abs(vx * x + vy * y);
  };
  let best: { x: number; y: number } | null = null, least = Infinity;
  for (const ax of axes) {
    const d = dx * ax[0] + dy * ax[1], over = half(a, ax) + half(b, ax) + gap - Math.abs(d);
    if (over <= 0) return null;
    if (over < least) { least = over; const s = d >= 0 ? over : -over; best = { x: ax[0] * s, y: ax[1] * s }; }
  }
  return best;
}

/** The ids of everything that stands on something else. What lies flat or hangs over the tables is in nobody's way. */
export function touching(tables: SeatTable[], objects: FloorObject[], room: Size): Set<string> {
  const px = (v: number, of: number) => (v / 100) * of;
  const all: (Solid & { id: string })[] = tables.map((t) => {
    const s = tableSpan(t), up = ((s.down - s.up) / 2) * M, [ox, oy] = turned(0, up, t.angle);
    return { id: t.id, x: px(t.x, room.w) + ox, y: px(t.y, room.h) + oy, hw: s.side * M, hh: ((s.up + s.down) / 2) * M, round: t.shape === "round", angle: t.angle };
  });
  for (const o of objects) {
    const k = THINGS[o.kind];
    if (!k || k.z !== undefined || o.kind === "entrance") continue;
    const f = thingForm(o);
    all.push({ id: o.id, x: px(o.x, room.w), y: px(o.y, room.h), hw: (f.w / 2) * M, hh: (f.h / 2) * M, round: k.hug, angle: o.angle });
  }
  const bad = new Set<string>();
  all.forEach((a, i) => all.slice(i + 1).forEach((b) => { if (pushApart(a, b, -4)) { bad.add(a.id); bad.add(b.id); } }));
  return bad;
}

/**
 * How big the floor is: a good two times what stands on it, so there is room
 * to walk, and never under the smallest. It grows in steps, so adding one table
 * doesn't shift the whole room each time.
 */
export function roomSize(tables: Tbl[], objects: (Size & { kind?: FloorObjectKind })[]): Size {
  const base = ROOM.w * ROOM.h;
  const need = tables.reduce((n, t) => { const r = tableReach({ ...t, angle: 0 }); return n + (r.hw * 2 + 8) * (r.hh * 2 + 8); }, 0)
    + objects.reduce((n, o) => { const z = objectIn({ ...o, angle: 0 }, ROOM); return n + (z.w / 100) * (z.h / 100) * base; }, 0);
  const k = Math.max(1, Math.ceil(Math.sqrt(need / 0.45 / base) * 10 - 1e-6) / 10);
  return { w: Math.round(ROOM.w * k), h: Math.round(ROOM.h * k) };
}

/**
 * Where a new thing goes: in line with the round tables while their rows
 * have a clear place, then in rows of its own, then anywhere clear, nearest the top. Never on a table,
 * a chair, the stage or the bar while the floor has space, and it does: the
 * room given is the one that already counts the new table.
 */
export function freeSpot(size: Size, tables: (Tbl & { x: number; y: number })[], objects: FloorObject[], room: Size = ROOM, round = false): { x: number; y: number } {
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
