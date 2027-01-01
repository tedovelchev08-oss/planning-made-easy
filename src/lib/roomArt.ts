/**
 * The room as a real place: tables, chairs and things rendered from above
 * (art/blender/invitations, room_pieces.py and pack_planner.py), one picture a
 * piece, so only what stands in the room is loaded. Everything here is in metres.
 */
import type { FloorObject, SeatTable } from "./data";
import { CHAIR_ROW, chairSpots, tableForm, tableSpan, thingForm, turned } from "./floor";
import { PIECES, SMALL } from "./roomPieces";
import type { Look, RoomLook } from "./looks";
import { THINGS, roundDance } from "./things";

const TAU = Math.PI * 2;
/** dots a metre in the pictures, and in the blurred ones that make the shadows */
const SHARP = 200, SOFT = 50;
/** a floor to cut from is this wide */
const CUT = 8.3;
/** where a shadow falls for something a metre high, how dark it is, and how dark it is right underneath */
const SUN: Record<Look, [number, number, number, number]> = { lawn: [0.34, -0.27, 0.46, 0.34], barn: [0.1, 0.1, 0.34, 0.44], hall: [0.12, 0.08, 0.2, 0.3] };
const DANCE: Record<Look, { pic: string; edge?: string }> = { lawn: { pic: "white" }, barn: { pic: "oak", edge: "#3a2616" }, hall: { pic: "marble", edge: "#8a703f" } };

export const floorPicture = (look: Look) => `/room/${look}-floor.webp`;
export const viewPicture = (look: Look) => `/room/${look}-view.webp`;

/* ------------------------------ pictures ------------------------------ */

interface Pic { im: HTMLImageElement; ok: boolean; smaller: HTMLCanvasElement[] }
const pics = new Map<string, Pic>();
const waiting = new Set<() => void>();
let arrived = 0, telling = false;

/** calls back once new pictures are in, several at a time; `picturesIn` tells whether anything changed */
export const onPictures = (f: () => void) => { waiting.add(f); return () => { waiting.delete(f); }; };
export const picturesIn = () => arrived;

function pic(name: string): Pic {
  let p = pics.get(name);
  if (!p) {
    const im = new Image(), made: Pic = { im, ok: false, smaller: [] };
    pics.set(name, (p = made));
    im.onload = () => {
      made.ok = true;
      if (telling) return;
      telling = true;
      window.setTimeout(() => { telling = false; arrived++; waiting.forEach((f) => f()); }, 30);
    };
    // gone offline for a moment: asked for again the next time it is needed
    im.onerror = () => { window.setTimeout(() => pics.delete(name), 4000); };
    im.src = `/room/${name}.webp`;
  }
  return p;
}

/** the picture at a size near the one it is drawn in: halved, and halved again, so nothing shimmers from afar */
function near(name: string, scale: number): CanvasImageSource & { width: number; height: number } | null {
  const p = pic(name);
  if (!p.ok) return null;
  let k = 0;
  while (scale <= 0.5 && k < 4) { scale *= 2; k++; }
  for (let i = 1; i <= k; i++) {
    if (p.smaller[i]) continue;
    const from = i > 1 ? p.smaller[i - 1] : p.im, z = document.createElement("canvas");
    z.width = Math.max(1, from.width >> 1); z.height = Math.max(1, from.height >> 1);
    const c = z.getContext("2d");
    if (!c) return p.im;
    c.imageSmoothingQuality = "high";
    c.drawImage(from, 0, 0, z.width, z.height);
    p.smaller[i] = z;
  }
  return k ? p.smaller[k] : p.im;
}

/* ------------------------------ drawing ------------------------------ */

type Ctx = CanvasRenderingContext2D;
const dots = (g: Ctx) => { const m = g.getTransform(); return Math.hypot(m.a, m.b); };

function put(g: Ctx, name: string, x: number, y: number, deg = 0, grow = 1) {
  const p = PIECES[name], im = p && near(name, (dots(g) * grow) / SHARP);
  if (!im) return;
  g.save();
  g.translate(x, y); g.rotate((deg / 360) * TAU); g.scale(grow, grow);
  g.drawImage(im, -p[0], -p[1], p[0] * 2, p[1] * 2);
  g.restore();
}

function shade(g: Ctx, name: string, x: number, y: number, deg: number, tall: number, sun: Look, grow = 1) {
  const p = PIECES[name];
  if (!p) return;
  const set = /^(lawn|barn|hall)-/.exec(name)?.[1] ?? "things", s = pic(`${set}-s`);
  if (!s.ok) return;
  const [, , cx, cy] = p, hx = p[0] + 0.18, hy = p[1] + 0.18, [sx, sy, far, under] = SUN[sun];
  const x0 = Math.max(0, (cx - hx) * SOFT), y0 = Math.max(0, (cy - hy) * SOFT);
  const x1 = Math.min(s.im.width, (cx + hx) * SOFT), y1 = Math.min(s.im.height, (cy + hy) * SOFT);
  for (const [dx, dy, dark] of [[0, 0, under], [sx * tall, sy * tall, far]]) {
    g.save();
    g.globalAlpha = dark;
    g.translate(x + dx, y + dy); g.rotate((deg / 360) * TAU); g.scale(grow, grow);
    g.drawImage(s.im, x0, y0, x1 - x0, y1 - y0, x0 / SOFT - cx, y0 / SOFT - cy, (x1 - x0) / SOFT, (y1 - y0) / SOFT);
    g.restore();
  }
}

/** the couple's initials, in the middle of the white dance floor */
function initials(g: Ctx, letters: string, size: number) {
  const a = [...letters.toUpperCase()];
  if (!a.length) return;
  const write = (s: string, x: number, y: number) => { g.save(); g.translate(x, y); g.scale(0.01, 0.01); g.font = '300 150px "Cormorant Garamond", Georgia, serif'; g.fillText(s, 0, 0); g.restore(); };
  g.save();
  g.scale(size, size);
  g.fillStyle = g.strokeStyle = "#a98345";
  g.textBaseline = "alphabetic";
  if (a.length > 1) {
    g.textAlign = "right"; write(a[0], -0.2, 0.2);
    g.textAlign = "left"; write(a[1], 0.2, 0.62);
    g.lineWidth = 0.014; g.beginPath(); g.moveTo(-0.3, 0.8); g.lineTo(0.32, -0.75); g.stroke();
  } else { g.textAlign = "center"; write(a[0], 0, 0.45); }
  g.restore();
}

/** a dance floor, a stage, a rug: cut to size out of a large picture, never stretched */
function flat(g: Ctx, o: FloorObject, room: RoomLook, letters: string) {
  const k = THINGS[o.kind], f = thingForm(o), cut = o.kind === "dance" ? DANCE[o.look ?? room.dance] : { pic: k.pic!, edge: k.edge };
  const [sx, sy] = SUN[room.floor], px = dots(g);
  g.save();
  if (roundDance(o, room)) {
    const w = Math.min(f.w, f.h), p = pic("white");
    g.save();
    g.shadowColor = "rgba(20,14,8,.5)"; g.shadowBlur = 0.1 * px; g.fillStyle = "#8d877c";
    g.beginPath(); g.arc(0, 0, (w / 2) * 0.985, 0, TAU); g.fill();
    g.restore();
    g.rotate(((o.angle ?? 0) / 360) * TAU);
    const im = p.ok && near("white", (px * w) / p.im.width);
    if (im) g.drawImage(im, -w / 2, -w / 2, w, w);
    initials(g, letters, w / 5.5);
    g.restore();
    return;
  }
  const { w, h } = f, t = k.tall;
  g.save();
  g.shadowColor = `rgba(20,14,8,${0.35 + t * 0.4})`; g.shadowBlur = (0.05 + t * 0.3) * px; g.shadowOffsetX = sx * t * px; g.shadowOffsetY = sy * t * px;
  g.rotate(((o.angle ?? 0) / 360) * TAU);
  g.fillStyle = cut.edge ?? "#cfc8ba";
  g.fillRect(-w / 2, -h / 2, w, h);
  g.restore();
  g.rotate(((o.angle ?? 0) / 360) * TAU);
  const b = o.kind === "rug" ? 0.1 : cut.edge ? 0.05 : 0, iw = w - 2 * b, ih = h - 2 * b, name = `floor-${cut.pic}`, p = pic(name);
  const im = p.ok && near(name, (px * CUT) / p.im.width);
  // half a marble tile in, so the squares meet where two cuts do
  if (im) for (let x = 0, q = im.width / CUT, in_ = cut.pic === "marble" ? 0.3 : 0, step = CUT - in_; x < iw - 0.001; x += step) for (let y = 0; y < ih - 0.001; y += step) {
    const cw = Math.min(step, iw - x), ch = Math.min(step, ih - y);
    g.drawImage(im, in_ * q, in_ * q, cw * q, ch * q, -iw / 2 + x, -ih / 2 + y, cw, ch);
  }
  if (o.kind === "stage") {
    g.fillStyle = "rgba(0,0,0,.22)"; g.fillRect(-w / 2, h / 2 - 0.06, w, 0.06);
    for (const s of [-1, 1]) { g.fillStyle = "#4a3a2d"; g.fillRect(s * (w / 2 - 0.65) - 0.45, h / 2, 0.9, 0.26); g.fillStyle = "rgba(255,240,220,.12)"; g.fillRect(s * (w / 2 - 0.65) - 0.45, h / 2, 0.9, 0.03); }
  }
  g.restore();
}

const MADE: Record<string, string> = { rect: "long", sweetheart: "head" };

/** a table with its chairs, around the middle of the drawing; `sat` is how many chairs when too many guests sit there */
export function paintTable(g: Ctx, t: SeatTable, room: RoomLook, sat = t.capacity) {
  const f = tableForm(t), look = t.look ?? room.table, chair = `${room.chair}-chair`, name = `${look}-${MADE[f.as] ?? f.as}-${f.n}`;
  // no two chairs are set down quite alike
  const spots = chairSpots(t, Math.max(sat, t.capacity)).map((s, j) => ({ ...s, angle: s.angle + (((t.name.length * 7 + j * 13) % 9) - 4) * 0.6 }));
  for (const s of spots) shade(g, chair, s.x, s.y, s.angle, 0.55, room.floor);
  shade(g, name, 0, 0, t.angle ?? 0, 0.75, room.floor);
  for (const s of spots) put(g, chair, s.x, s.y, s.angle);
  put(g, name, 0, 0, t.angle);
}

/** anything else in the room, around the middle of the drawing */
export function paintThing(g: Ctx, o: FloorObject, room: RoomLook, letters: string) {
  const k = THINGS[o.kind];
  if (!k || o.kind === "entrance") return;
  if (k.way === "flat") { flat(g, o, room, letters); return; }
  const f = thingForm(o), name = f.n ? `${o.kind}-${f.n}` : o.kind, a = o.angle ?? 0;
  if (k.way === "rows") {
    const chair = `${room.chair}-chair`, at: [number, number, number][] = [];
    for (let r = 0; r < f.rows!; r++) for (let c = 0; c < f.cols!; c++) {
      const [x, y] = turned((c - (f.cols! - 1) / 2) * CHAIR_ROW.x, (r - (f.rows! - 1) / 2) * CHAIR_ROW.y, a);
      at.push([x, y, a + (((r * 5 + c * 13) % 9) - 4) * 0.5]);
    }
    for (const [x, y, q] of at) shade(g, chair, x, y, q, 0.55, room.floor);
    for (const [x, y, q] of at) put(g, chair, x, y, q);
    return;
  }
  shade(g, name, 0, 0, a, k.tall, room.floor, f.z);
  put(g, name, 0, 0, a, f.z);
}

/** how wide and deep a drawing must be to hold a thing and its shadow, in metres */
export function roomFor(item: { table: SeatTable } | { thing: FloorObject }): { w: number; h: number } {
  const [hw, hh, a, tall] = "table" in item
    ? [tableSpan(item.table).side, Math.max(tableSpan(item.table).up, tableSpan(item.table).down), item.table.angle ?? 0, 0.75]
    : [thingForm(item.thing).w / 2, thingForm(item.thing).h / 2, item.thing.angle ?? 0, THINGS[item.thing.kind]?.tall ?? 0];
  const [x1, y1] = turned(hw, hh, a), [x2, y2] = turned(hw, -hh, a), air = 0.35 + tall * 0.4;
  return { w: 2 * (Math.max(Math.abs(x1), Math.abs(x2)) + air), h: 2 * (Math.max(Math.abs(y1), Math.abs(y2)) + air) };
}

/** a little picture for the panel: where it lies on /room/small.webp (150 by 100 each, ten a row), at half that size */
export function smallPicture(name: string): { backgroundImage: string; backgroundPosition: string; backgroundSize: string } | null {
  const i = SMALL.indexOf(name);
  if (i < 0) return null;
  return { backgroundImage: "url(/room/small.webp)", backgroundPosition: `-${(i % 10) * 75}px -${Math.floor(i / 10) * 50}px`, backgroundSize: "750px auto" };
}
