/**
 * Seating's pieces: the shapes and finishes, where tables may stand and how
 * they settle on the floor, and the table and furniture on the plan.
 */
import React, { useRef } from "react";
import { motion, useMotionValue, type MotionValue } from "framer-motion";
import { FloorObject, SeatTable, TableShape, TableSkin, initials } from "../../lib/data";
import { M, pushApart, tableReach, tableSpan, thingForm, turned } from "../../lib/floor";
import type { RoomLook } from "../../lib/looks";
import { THINGS, roundDance } from "../../lib/things";
import { Picture, useDrafted, type Draft } from "./RoomItem";
import { useT } from "../../lib/i18n";

/** Shapes in the order the menus offer them; names are se.shape.<id>. */
export const SHAPES: TableShape[] = ["round", "rect", "square", "head", "sweetheart"];

/**
 * How each surface paints. Pure CSS gradients: the floor can hold twenty
 * tables and they cost nothing to download.
 */
export const SKIN: Record<TableSkin, { surface: string; ring: string; ink: string; sub: string }> = {
  linen: { surface: "var(--linen)", ring: "var(--linen-ring)", ink: "var(--linen-ink)", sub: "var(--linen-sub)" },
  marble: { surface: "var(--marble)", ring: "var(--marble-ring)", ink: "var(--marble-ink)", sub: "var(--marble-sub)" },
  oak: { surface: "var(--oak)", ring: "var(--oak-ring)", ink: "var(--oak-ink)", sub: "var(--oak-sub)" },
  noir: { surface: "var(--noir)", ring: "var(--noir-ring)", ink: "var(--noir-ink)", sub: "var(--noir-sub)" },
};

export const skinOf = (t: SeatTable): TableSkin => t.skin ?? "linen";

/** Snap a percentage to the same 1% grid dragging commits to. */
export const snapPct = (v: number) => Math.round(v * 100) / 100;

/**
 * Clamp a centre position so the whole element stays on the floor, measuring
 * the element rather than assuming a size. Shared by dragging and by the
 * keyboard nudge so both land in exactly the same place.
 */
export function clampToFloor(el: HTMLElement | null, canvas: HTMLElement | null, xPct: number, yPct: number): { x: number; y: number } | null {
  if (!el || !canvas) return null;
  const c = canvas.getBoundingClientRect();
  const r = el.getBoundingClientRect();
  if (!c.width || !c.height) return null;
  const halfW = (r.width / 2 / c.width) * 100;
  const halfH = (r.height / 2 / c.height) * 100;
  return {
    x: snapPct(Math.min(100 - halfW, Math.max(halfW, xPct))),
    y: snapPct(Math.min(100 - halfH, Math.max(halfH, yPct))),
  };
}

/**
 * Arrow keys move whatever is focused; Shift jumps five times as far.
 * WCAG 2.2 (Dragging Movements) asks for a single-pointer alternative to any
 * drag; this is it for tables and room objects.
 */
export function arrowDelta(key: string, shift: boolean): { dx: number; dy: number } | null {
  const step = shift ? 5 : 1;
  if (key === "ArrowLeft") return { dx: -step, dy: 0 };
  if (key === "ArrowRight") return { dx: step, dy: 0 };
  if (key === "ArrowUp") return { dx: 0, dy: -step };
  if (key === "ArrowDown") return { dx: 0, dy: step };
  return null;
}

/**
 * A table's name with its numbers in lining figures: Italiana's old-style
 * "1" reads as "ı", which won't do on a chart the venue reads.
 */
export function TableName({ name }: { name: string }) {
  return <>{name.split(/(\d+)/).map((part, i) => (/^\d+$/.test(part) ? <span key={i} className="font-sans font-light tabular-nums" style={{ fontSize: "0.86em" }}>{part}</span> : part))}</>;
}

/** First names, or the whole name when there's only one word. */
export const firstName = (name: string) => name.trim().split(/\s+/)[0] ?? name;

/**
 * Letting go after a drag also counts as a click on what was dragged, so
 * every table moved used to open its window. That one click is swallowed.
 */
function useDropNotClick() {
  const dragged = useRef(false);
  return {
    onPointerDownCapture: () => { dragged.current = false; },
    onDragStart: () => { dragged.current = true; },
    onClickCapture: (e: React.MouseEvent) => {
      if (!dragged.current) return;
      dragged.current = false;
      if (e.detail === 0) return; // pressed with the keyboard
      e.preventDefault();
      e.stopPropagation();
    },
  };
}

/* ------------------------------ the room's furniture ------------------------------ */

/** both offsets of what is being dragged, for the frame that goes along with it */
type Carry = { x: MotionValue<number>; y: MotionValue<number> };
interface Carried {
  /** two fingers are zooming the room: what they started on stays put */
  pinching: React.RefObject<boolean>;
  canvasRef: React.RefObject<HTMLDivElement | null>;
  carry: Carry;
  /** taken hold of: it becomes the chosen one */
  onGrab: () => void;
  /** `exact` with the arrow keys; a hand's drop may slide into line with a neighbour */
  onMove: (x: number, y: number, exact?: boolean) => void;
  /** bigger, smaller or turned, with the keyboard */
  onKey: (key: "+" | "-" | "r") => void;
  announce: (msg: string) => void;
}

/** What tables and things share: dragging, and the same with the arrow keys. The drop commits the element's measured centre, never the pointer, so where it was grabbed doesn't matter. */
function useCarried({ pinching, canvasRef, carry, onGrab, onMove, onKey, announce }: Carried, at: { x: number; y: number }, name: string) {
  const { t } = useT();
  const ref = useRef<HTMLDivElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const drop = useDropNotClick();
  const rest = () => { x.set(0); y.set(0); carry.x.set(0); carry.y.set(0); };
  return {
    ref, x, y,
    props: {
      ...drop,
      drag: true, dragMomentum: false, tabIndex: 0, role: "group", "aria-label": t("se.moveHint", { name }),
      onDragStart: () => { drop.onDragStart(); if (!pinching.current) onGrab(); },
      onDrag: () => { if (pinching.current) rest(); else { carry.x.set(x.get()); carry.y.set(y.get()); } },
      onDragEnd: () => {
        const canvas = canvasRef.current, el = ref.current;
        if (canvas && el) {
          const c = canvas.getBoundingClientRect(), r = el.getBoundingClientRect();
          const next = clampToFloor(el, canvas, ((r.left + r.width / 2 - c.left) / c.width) * 100, ((r.top + r.height / 2 - c.top) / c.height) * 100);
          if (next) onMove(next.x, next.y);
        }
        rest();
      },
      onKeyDown: (e: React.KeyboardEvent) => {
        if (e.target !== e.currentTarget) return; // a seat inside has its own keys
        const key = e.key === "=" ? "+" : e.key.toLowerCase();
        if (!e.ctrlKey && !e.metaKey && !e.altKey && (key === "+" || key === "-" || key === "r")) { e.preventDefault(); onKey(key); return; }
        const d = arrowDelta(e.key, e.shiftKey);
        if (!d) return;
        e.preventDefault();
        const next = clampToFloor(ref.current, canvasRef.current, at.x + d.dx, at.y + d.dy);
        if (!next) return;
        onMove(next.x, next.y, true);
        announce(t("se.moved", { name, x: Math.round(next.x), y: Math.round(next.y) }));
      },
    },
  };
}

/**
 * A thing in the room (dance floor, bar…). In the plain plan it is drawn like
 * an architect would: a hairline outline and its name in italic, under the
 * tables. In a real room it is its own picture.
 */
export function VenueNode({ obj: saved, zoom, room, letters, faint, draft, onOpen, ...carried }: Carried & {
  obj: FloorObject;
  zoom: number;
  room: RoomLook | undefined;
  /** the couple's initials, for the dance floor */
  letters: string;
  /** it hangs over a table: seen through, so the table can be read */
  faint: boolean;
  draft: Draft;
  onOpen: (byKey: boolean) => void;
}) {
  const { t } = useT();
  const obj = useDrafted(draft, saved.id)?.thing ?? saved;
  const k = THINGS[obj.kind], f = thingForm(obj), s = M * zoom, round = roundDance(obj, room) || !!k.hug;
  const name = obj.label || t(`se.obj.${obj.kind}`);
  const { ref, x, y, props } = useCarried(carried, obj, name);
  const art = !!room && obj.kind !== "entrance", side = roundDance(obj, room) ? Math.min(f.w, f.h) : 0;
  const w = (side || f.w) * s, h = (side || f.h) * s;
  const [ax, ay] = turned(w, h, obj.angle), [bx, by] = turned(w, -h, obj.angle);
  const box = { w: round ? w : Math.max(Math.abs(ax), Math.abs(bx)), h: round ? w : Math.max(Math.abs(ay), Math.abs(by)) };
  // what hangs over the tables is taken by its middle, so the seats under it can still be reached
  const hit = art && k.z === 3 ? { w: Math.min(w, Math.max(30, 0.9 * s)), h: Math.min(h, Math.max(30, 0.9 * s)) } : { w, h };
  return (
    <motion.div
      {...props} dragElastic={0.06}
      style={{ left: `${obj.x}%`, top: `${obj.y}%`, x, y }}
      className={`absolute ${art && k.z === 3 ? "pointer-events-none z-20" : k.z === 0 ? "z-0" : "z-[5]"} cursor-grab focus-visible:z-30 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bronze active:cursor-grabbing`}
    >
      <div ref={ref} className="relative -translate-x-1/2 -translate-y-1/2" style={{ width: box.w, height: box.h }}>
        {art && <Picture item={{ thing: obj }} room={room} letters={letters} s={s} faint={faint} />}
        <button
          type="button" data-thing={obj.id} onClick={(e) => onOpen(e.detail === 0)}
          aria-label={t("se.editOrRemove", { name })} title={art ? name : undefined}
          className={`pointer-events-auto absolute left-1/2 top-1/2 flex cursor-pointer items-center justify-center text-center transition ${round ? "rounded-full" : "rounded-[3px]"} ${art ? "" : `border hover:bg-lit/40 ${obj.kind === "entrance" ? "border-dashed" : ""} ${obj.kind === "entrance" && room ? "bg-lit/50" : obj.kind === "dance" ? "bg-[repeating-linear-gradient(45deg,rgb(122_92_40/.06)_0_12px,transparent_12px_24px)]" : "bg-lit/25"}`}`}
          style={{ width: hit.w, height: hit.h, transform: `translate(-50%,-50%) rotate(${obj.angle ?? 0}deg)`, borderColor: "color-mix(in srgb, var(--color-bronze) 40%, transparent)" }}
        >
          {!art && <span className="px-1 font-accent italic leading-tight text-patch-ink" style={{ fontSize: Math.max(11, Math.min(20, 19 * zoom, (w / Math.max(...name.split(" ").map((z) => z.length))) * 2)), transform: `rotate(${-(obj.angle ?? 0)}deg)` }}>{name}</span>}
        </button>
        {art && obj.label && <span className="pointer-events-none absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 whitespace-nowrap rounded-full bg-[var(--pl-card)]/90 px-2.5 py-0.5 font-accent text-[14px] italic">{obj.label}</span>}
      </div>
    </motion.div>
  );
}

/** One table to drag about. Its own component so each table owns its motion values. */
export function TableNode({ table, chosen, children, ...carried }: Carried & { table: SeatTable; chosen: boolean; children: React.ReactNode }) {
  const { ref, x, y, props } = useCarried(carried, table, table.name);
  return (
    <motion.div
      {...props} dragElastic={0.08}
      style={{ left: `${table.x}%`, top: `${table.y}%`, x, y }}
      className={`absolute ${chosen ? "z-[15]" : "z-10"} cursor-grab rounded-full focus-visible:z-30 focus-visible:outline-2 focus-visible:outline-offset-8 focus-visible:outline-bronze active:z-30 active:cursor-grabbing`}
    >
      <div ref={ref} className="-translate-x-1/2 -translate-y-1/2">{children}</div>
    </motion.div>
  );
}

/**
 * Where each table is drawn: where it was put, nudged just enough that no
 * two tables' chairs touch, and kept on the floor. Positions in %, sizes
 * as half-extents in px; a few rounds of pushing overlapping pairs apart.
 */
export type Footprint = { id: string; x: number; y: number; hw: number; hh: number; round?: boolean; /** turned to neither side: then hw and hh are as it stands straight */ angle?: number };

/** the place a table takes with its chairs, in px */
export function footprint(t: SeatTable, sc: number): Footprint {
  const base = { id: t.id, x: t.x, y: t.y, round: t.shape === "round" };
  if (base.round || !((t.angle ?? 0) % 90)) { const r = tableReach(t); return { ...base, hw: r.hw * sc, hh: r.hh * sc }; }
  const s = tableSpan(t);
  return { ...base, hw: s.side * M * sc, hh: Math.max(s.up, s.down) * M * sc, angle: t.angle };
}

export function layoutTables(tables: Footprint[], floor: { w: number; h: number }): Map<string, { x: number; y: number }> {
  return settle(tables, floor).at;
}

/**
 * The room keeps its size and proportion. Tables are first nudged apart at
 * the natural scale; only a room genuinely too full for its floor draws its
 * furniture a little smaller, step by step, until no two chairs touch.
 * A table just put down (`held`) stays where it was put, and the others make
 * way; only if they can't does it give a little too. A room where nothing
 * touches is drawn exactly as saved, a touch smaller if that is what it takes.
 */
const EASE = 0.12;

export function roomLayout(footprints: (scale: number) => Footprint[], floor: { w: number; h: number }, base: number, min: number, held?: string) {
  for (let sc = base; sc >= Math.max(min, base - EASE) - 1e-9; sc -= 0.04) {
    const r = settle(footprints(sc), floor, held, held ? 60 : 0);
    if (r.clear) return { scale: sc, at: r.at };
  }
  for (let sc = base; sc >= min - 1e-9; sc -= 0.04) {
    const r = settle(footprints(sc), floor);
    if (r.clear) return { scale: sc, at: r.at };
  }
  return { scale: min, at: settle(footprints(min), floor).at };
}

export function settle(tables: Footprint[], floor: { w: number; h: number }, held?: string, rounds = 40): { at: Map<string, { x: number; y: number }>; clear: boolean } {
  const pts = tables.map((t) => ({ id: t.id, x: (t.x / 100) * floor.w, y: (t.y / 100) * floor.h, hw: t.hw, hh: t.hh, round: !!t.round, angle: t.angle }));
  type P = (typeof pts)[number];
  /** how far two tables' chairs are inside each other's room, and the way out; round ones pack like coins */
  const clash = (a: P, b: P, gap: number): { x: number; y: number } | null => {
    if (a.angle || b.angle) return pushApart(a, b, gap);
    const dx = b.x - a.x, dy = b.y - a.y;
    if (a.round && b.round) {
      const d = Math.hypot(dx, dy), over = a.hw + b.hw + gap - d;
      return over <= 0 ? null : d < 1 ? { x: over, y: 0 } : { x: (dx / d) * over, y: (dy / d) * over };
    }
    const ox = a.hw + b.hw + gap - Math.abs(dx), oy = a.hh + b.hh + gap - Math.abs(dy);
    if (ox <= 0 || oy <= 0) return null;
    // push along the axis that needs the smaller move
    return ox < oy ? { x: dx >= 0 ? ox : -ox, y: 0 } : { x: 0, y: dy >= 0 ? oy : -oy };
  };
  const keepIn = (p: (typeof pts)[number]) => {
    const r = ((p.angle ?? 0) * Math.PI) / 180, c = Math.abs(Math.cos(r)), n = Math.abs(Math.sin(r)), hw = p.hw * c + p.hh * n, hh = p.hw * n + p.hh * c;
    p.x = Math.min(floor.w - hw, Math.max(hw, p.x));
    p.y = Math.min(floor.h - hh, Math.max(hh, p.y));
  };
  pts.forEach(keepIn);
  for (let round = 0; round < rounds; round++) {
    let moved = false;
    for (let i = 0; i < pts.length; i++) {
      for (let j = i + 1; j < pts.length; j++) {
        const a = pts[i], b = pts[j];
        const out = clash(a, b, 6);
        if (!out) continue;
        moved = true;
        const ga = a.id === held ? 0 : b.id === held ? 1 : 0.5;
        a.x -= out.x * ga; a.y -= out.y * ga;
        b.x += out.x * (1 - ga); b.y += out.y * (1 - ga);
        keepIn(a); keepIn(b);
      }
    }
    if (!moved) break;
  }
  const clear = pts.every((a, i) => pts.every((b, j) => j <= i || !clash(a, b, 2)));
  return { at: new Map(pts.map((p) => [p.id, { x: (p.x / floor.w) * 100, y: (p.y / floor.h) * 100 }])), clear };
}

/** the two of them, at the sweetheart table: two linked rings */
export function CoupleRings({ a, b }: { a: string; b: string }) {
  const { t } = useT();
  return (
    <span className="flex items-center gap-1.5" aria-label={t("se.couple", { a, b })}>
      <span className="flex h-9 w-9 items-center justify-center rounded-full bg-[var(--pl-onyx)] text-[11px] font-medium text-[var(--pl-gold)]">{initials(a)}</span>
      <svg width="22" height="14" viewBox="0 0 22 14" aria-hidden="true"><circle cx="7.5" cy="7" r="5.5" fill="none" stroke="#c9a86a" strokeWidth="1.4" /><circle cx="14.5" cy="7" r="5.5" fill="none" stroke="#7a5c28" strokeWidth="1.4" /></svg>
      <span className="flex h-9 w-9 items-center justify-center rounded-full bg-[var(--pl-onyx)] text-[11px] font-medium text-[var(--pl-gold)]">{initials(b)}</span>
    </span>
  );
}
