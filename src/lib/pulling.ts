import type { FloorObject, SeatTable } from "./data";
import { CHAIR_ROW, M, SIZES, asSaved, tableForm, tableSpan, thingForm, turned, type Size } from "./floor";
import type { RoomLook } from "./looks";
import { THINGS, roundDance } from "./things";

/** something chosen in the room */
export type Item = { table: SeatTable; thing?: undefined } | { thing: FloorObject; table?: undefined };
export const placeOf = (i: Item) => i.table ?? i.thing;

/** the dots of what is chosen, in metres from its middle as it stands straight; sx and sy say which way each one pulls */
export interface Grip { does: "end" | "all" | "corner" | "side" | "turn"; x: number; y: number; sx: number; sy: number }

/** half its width and depth without chairs, and how far it reaches with them */
function sizes(i: Item, room: RoomLook | undefined) {
  if (i.table) {
    const f = tableForm(i.table), s = tableSpan(i.table);
    return { p: f.w / 2, q: f.h / 2, ...s, circle: f.as === "round" };
  }
  const f = thingForm(i.thing), circle = !!THINGS[i.thing.kind]?.hug || roundDance(i.thing, room);
  const p = (circle && i.thing.kind === "dance" ? Math.min(f.w, f.h) : f.w) / 2, q = (circle ? p * 2 : f.h) / 2;
  return { p, q, side: p + 0.05, up: q + 0.05, down: q + 0.05, circle };
}

/** how the frame around it runs, a little outside everything; `s` is px to a metre on the screen */
export function frameOf(i: Item, room: RoomLook | undefined) {
  const z = sizes(i, room), e = 0.06;
  return { side: z.side + e, up: z.up + e, down: z.down + e, circle: z.circle };
}

const edge = (s: number) => 0.06 + 4 / s;

export function gripsOf(i: Item, room: RoomLook | undefined, s: number, floor: Size): Grip[] {
  const { side, up, down, circle } = sizes(i, room), e = edge(s), out: Grip[] = [];
  const way = i.table ? i.table.shape : THINGS[i.thing.kind]?.way;
  const both = [-1, 1];
  if (i.table && tableForm(i.table).as === "sweetheart") { /* made for two: it only turns */ }
  else if (way === "long" || (i.table && ["rect", "head"].includes(tableForm(i.table).as))) for (const t of both) out.push({ does: "end", x: t * (side + e), y: (down - up) / 2, sx: t, sy: 0 });
  else if (circle) for (const t of both) for (const u of both) out.push({ does: "all", x: t * (side + e) * Math.SQRT1_2, y: u * (side + e) * Math.SQRT1_2, sx: t, sy: u });
  else if (way === "flat" || way === "rows") {
    // a narrow thing keeps its corners free, or nobody could get hold of its middle
    if (Math.min(side, up) * s > 34) for (const t of both) for (const u of both) out.push({ does: "corner", x: t * (side + e), y: u > 0 ? down + e : -up - e, sx: t, sy: u });
    for (const t of both) out.push({ does: "side", x: t * (side + e), y: 0, sx: t, sy: 0 }, { does: "side", x: 0, y: t > 0 ? down + e : -up - e, sx: 0, sy: t });
  } else for (const t of both) for (const u of both) out.push({ does: "all", x: t * (side + e), y: u > 0 ? down + e : -up - e, sx: t, sy: u });
  // the arrow that turns it stands above, or below when that would be outside the room
  const at = placeOf(i), [, ty] = turned(0, -up - 34 / s, at.angle), above = (at.y / 100) * (floor.h / M) + ty > 16 / s;
  out.push({ does: "turn", x: 0, y: above ? -up - 34 / s : down + 34 / s, sx: 0, sy: above ? -1 : 1 });
  return out;
}

const step = (x: number, by: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, Math.round(Math.round(x / by) * by * 100) / 100));

/** moved by metres, in the directions it stands in, and kept whole on the floor */
function moved<T extends Item>(i: T, x: number, y: number, room: RoomLook | undefined, floor: Size): T {
  const at = placeOf(i), [dx, dy] = turned(x, y, at.angle), z = sizes(i, room), W = floor.w / M, H = floor.h / M;
  const a = z.side, b = Math.max(z.up, z.down), r = ((at.angle ?? 0) * Math.PI) / 180, c = z.circle ? 1 : Math.abs(Math.cos(r)), n = z.circle ? 0 : Math.abs(Math.sin(r));
  const hw = Math.min(W / 2, a * c + b * n), hh = Math.min(H / 2, a * n + b * c);
  const put = { x: Math.min(W - hw, Math.max(hw, (at.x / 100) * W + dx)), y: Math.min(H - hh, Math.max(hh, (at.y / 100) * H + dy)) };
  const place = { x: Math.round((put.x / W) * 1e4) / 100, y: Math.round((put.y / H) * 1e4) / 100 };
  return (i.table ? { table: { ...i.table, ...place } } : { thing: { ...i.thing, ...place } }) as T;
}
export const keptIn = <T extends Item>(i: T, room: RoomLook | undefined, floor: Size): T => moved(i, 0, 0, room, floor);

/**
 * What it becomes when a dot is pulled to a place: `x` and `y` in metres from
 * where its middle was. The other end stays where it is. A table never gets
 * smaller than the guests who sit there.
 */
export function pulled(i: Item, grip: Grip, x: number, y: number, o: { room: RoomLook | undefined; floor: Size; s: number; seated?: number }): Item {
  const at = placeOf(i), [lx, ly] = turned(x, y, -(at.angle ?? 0)), was = sizes(i, o.room), e = edge(o.s);
  const withAt = (v: Partial<FloorObject>): Item => (i.table ? { table: { ...i.table, ...v } as SeatTable } : { thing: { ...i.thing, ...v } });
  if (grip.does === "turn") {
    let a = (Math.atan2(y, x) * 180) / Math.PI + (grip.sy < 0 ? 90 : -90);
    const square = Math.round(a / 90) * 90;
    a = Math.abs(a - square) < 6 ? square : Math.round(a / 15) * 15;
    return keptIn(withAt({ angle: ((a % 360) + 360) % 360 }), o.room, o.floor);
  }
  // how far out along its own corner; past the middle is simply small
  const far = Math.max(0, (grip.sx * lx + grip.sy * ly) * (grip.sx && grip.sy ? Math.SQRT1_2 : 1));
  if (i.table) {
    const t = i.table, form = tableForm(t);
    const list = SIZES[form.as].filter((n) => n >= (o.seated ?? 0));
    if (!list.length) return i;
    const want = grip.does === "end" ? (grip.sx * lx - (was.side - was.p) - e + was.p) / 2 : form.as === "round" ? far - e - 0.62 : far / Math.SQRT2 - e - 0.55;
    const half = (n: number) => tableForm({ shape: form.as, capacity: n }).w / 2;
    const n = list.reduce((a, b) => (Math.abs(half(b) - want) < Math.abs(half(a) - want) ? b : a));
    if (n === form.n) return i;
    const next: Item = { table: { ...t, shape: form.as, capacity: n } };
    return moved(next, grip.does === "end" ? grip.sx * (half(n) - was.p) : 0, 0, o.room, o.floor);
  }
  const t = i.thing, k = THINGS[t.kind], f = thingForm(t);
  const grown = (w: number, h: number, sx: number, sy: number): Item => {
    const next: Item = { thing: { ...t, ...asSaved(w, h) } }, z = sizes(next, o.room);
    return moved(next, sx * (z.p - was.p), sy * (z.q - was.q), o.room, o.floor);
  };
  if (grip.does === "end") {
    const want = grip.sx * lx - (was.side - was.p) - e + was.p, n = k.ns!.reduce((a, b) => (Math.abs(b / 10 - want) < Math.abs(a / 10 - want) ? b : a));
    return grown(n / 10, f.h, grip.sx, 0);
  }
  if (grip.does === "all") {
    if (k.way === "flat") { const d = step(2 * (far - e - 0.05), 0.1, 2, 9); return grown(d, d, 0, 0); }
    const z = step(((f.z ?? 1) * far) / ((Math.abs(grip.x) + Math.abs(grip.y)) * Math.SQRT1_2), 0.05, 0.6, 1.8);
    return grown(k.w * z, k.h * z, 0, 0);
  }
  const w = grip.sx ? grip.sx * lx - e - 0.05 + was.p : f.w, h = grip.sy ? grip.sy * ly - e - 0.05 + was.q : f.h;
  if (k.way === "rows") return grown(step(w, CHAIR_ROW.x, CHAIR_ROW.x, CHAIR_ROW.x * 20), step(h, CHAIR_ROW.y, CHAIR_ROW.y, CHAIR_ROW.y * 14), grip.sx, grip.sy);
  // a marble floor comes in whole squares
  const by = t.kind === "dance" && o.room && (t.look ?? o.room.dance) === "hall" ? 0.7 : 0.1, lo = t.kind === "aisle" ? 0.8 : 1, top = by === 0.7 ? 14 : 16;
  return grown(grip.sx ? step(w, by, by === 0.7 ? 1.4 : lo, top) : f.w, grip.sy ? step(h, by, by === 0.7 ? 1.4 : lo, top) : f.h, grip.sx, grip.sy);
}

/** one size up or down, with the keyboard */
export function resized(i: Item, by: 1 | -1, o: { room: RoomLook | undefined; floor: Size; seated?: number }): Item {
  if (i.table) {
    const f = tableForm(i.table), list = SIZES[f.as].filter((n) => n >= (o.seated ?? 0)), n = by > 0 ? list.find((x) => x > f.n) : [...list].reverse().find((x) => x < f.n);
    return n === undefined ? i : keptIn({ table: { ...i.table, shape: f.as, capacity: n } }, o.room, o.floor);
  }
  const t = i.thing, k = THINGS[t.kind], f = thingForm(t);
  const to = (w: number, h: number) => keptIn({ thing: { ...t, ...asSaved(w, h) } }, o.room, o.floor);
  if (k.way === "long") { const n = k.ns![Math.min(k.ns!.length - 1, Math.max(0, k.ns!.indexOf(f.n!) + by))]; return to(n / 10, f.h); }
  if (k.way === "rows") return to(Math.max(1, f.cols! + by) * CHAIR_ROW.x, f.h);
  if (k.way === "free") { const z = step(f.z! + by * 0.1, 0.1, 0.6, 1.8); return to(k.w * z, k.h * z); }
  return to(step(f.w + by * 0.7, 0.1, 1, 16), step(f.h + by * 0.7, 0.1, 1, 16));
}

/** how big it is, in the words of se.size.<unit> */
export function sizeOf(i: Item, room: RoomLook | undefined): { unit: "chairs" | "rows" | "long" | "across" | "flat" | "percent"; n: string; m?: string } {
  if (i.table) return { unit: "chairs", n: String(i.table.capacity) };
  const k = THINGS[i.thing.kind], f = thingForm(i.thing), one = (x: number) => x.toFixed(1);
  if (k.way === "rows") return { unit: "rows", n: String(f.rows), m: String(f.cols) };
  if (k.way === "long") return { unit: "long", n: one(f.w) };
  if (k.way === "free") return { unit: "percent", n: String(Math.round(f.z! * 100)) };
  return roundDance(i.thing, room) ? { unit: "across", n: one(Math.min(f.w, f.h)) } : { unit: "flat", n: one(f.w), m: one(f.h) };
}
