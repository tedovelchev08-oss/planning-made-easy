/**
 * Seating's pieces: the shapes and finishes, where tables may stand and how
 * they settle on the floor, and the table and furniture on the plan.
 */
import React, { useRef } from "react";
import { motion, useMotionValue } from "framer-motion";
import { FloorObject, SeatTable, TableShape, TableSkin, initials } from "../../lib/data";
import { useT } from "../../lib/i18n";

/** Shapes in the order the menus offer them; names are se.shape.<id>. */
export const SHAPES: TableShape[] = ["round", "rect", "head", "sweetheart"];

/**
 * How each surface paints. Pure CSS gradients: the floor can hold twenty
 * tables and they cost nothing to download.
 */
export const SKIN: Record<TableSkin, { surface: string; ring: string; ink: string; sub: string }> = {
  linen: { surface: "linear-gradient(145deg,#FFFDFA 0%,#FBF4EA 55%,#F4E9D8 100%)", ring: "rgb(122 92 40 / 0.32)", ink: "#1c1a17", sub: "#6b5d48" },
  marble: { surface: "linear-gradient(140deg,#FDFDFC 0%,#F2F1EE 40%,#FAFAF8 62%,#ECEBE7 100%)", ring: "rgb(120 120 130 / 0.3)", ink: "#2E2E33", sub: "#5f5f68" },
  oak: { surface: "linear-gradient(135deg,#C89B6A 0%,#B98A58 30%,#C49466 52%,#AE7E4D 100%)", ring: "rgb(90 58 28 / 0.4)", ink: "#2c1c0e", sub: "#4f3a22" },
  noir: { surface: "linear-gradient(145deg,#2A2621 0%,#1A1815 55%,#0F0E0D 100%)", ring: "rgb(201 168 106 / 0.5)", ink: "#f7f2e8", sub: "rgb(247 242 232 / 0.72)" },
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

/**
 * A room object (dance floor, bar…), drawn like an architect's plan: a
 * hairline outline and its name in italic, under the tables.
 */
export function VenueNode({ obj, canvasRef, onMove, onOpen, announce }: {
  obj: FloorObject;
  canvasRef: React.RefObject<HTMLDivElement | null>;
  onMove: (x: number, y: number) => void;
  onOpen: () => void;
  announce: (msg: string) => void;
}) {
  const { t } = useT();
  const ref = useRef<HTMLDivElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const drop = useDropNotClick();
  const name = obj.label || t(`se.obj.${obj.kind}`);

  const commit = () => {
    const canvas = canvasRef.current;
    const el = ref.current;
    if (!canvas || !el) return;
    const c = canvas.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    const next = clampToFloor(el, canvas, ((r.left + r.width / 2 - c.left) / c.width) * 100, ((r.top + r.height / 2 - c.top) / c.height) * 100);
    if (next) onMove(next.x, next.y);
    x.set(0);
    y.set(0);
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    const d = arrowDelta(e.key, e.shiftKey);
    if (!d) return;
    e.preventDefault();
    const next = clampToFloor(ref.current, canvasRef.current, obj.x + d.dx, obj.y + d.dy);
    if (!next) return;
    onMove(next.x, next.y);
    announce(t("se.moved", { name, x: Math.round(next.x), y: Math.round(next.y) }));
  };

  return (
    <motion.div
      {...drop} drag dragMomentum={false} dragElastic={0.06} onDragEnd={commit} onKeyDown={onKeyDown}
      tabIndex={0} role="group" aria-label={t("se.moveHint", { name })}
      style={{ left: `${obj.x}%`, top: `${obj.y}%`, width: `${obj.w}%`, height: `${obj.h}%`, x, y }}
      className="absolute z-0 cursor-grab focus-visible:z-30 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--pl-bronze)] active:cursor-grabbing"
    >
      <div ref={ref} className="h-full w-full -translate-x-1/2 -translate-y-1/2">
        <button
          onClick={onOpen}
          aria-label={t("se.editOrRemove", { name })}
          className={`flex h-full w-full items-center justify-center rounded-[3px] border text-center transition hover:bg-white/40 ${obj.kind === "entrance" ? "border-dashed" : ""} ${obj.kind === "dance" ? "bg-[repeating-linear-gradient(45deg,rgb(122_92_40/.06)_0_12px,transparent_12px_24px)]" : "bg-white/25"}`}
          style={{ borderColor: "rgb(122 92 40 / 0.4)" }}
        >
          <span className="px-2 font-accent text-[15px] italic text-[#5c4a2e]">{name}</span>
        </button>
      </div>
    </motion.div>
  );
}

/** Rough sizes as a share of the floor, for keeping new things apart. */
export const footprint = (shape: TableShape) =>
  shape === "head" ? { w: 30, h: 14 } : shape === "rect" ? { w: 26, h: 14 } : shape === "sweetheart" ? { w: 14, h: 10 } : { w: 17, h: 24 };

/**
 * The first spot on a loose grid that touches neither a table nor a room
 * object. It used to look only at tables, by a rough width, so a new table
 * could land on the stage or half on a neighbour.
 */
export function freeSpot(size: { w: number; h: number }, tables: SeatTable[], objects: FloorObject[]): { x: number; y: number } {
  const boxes = [
    ...tables.map((t) => ({ x: t.x, y: t.y, ...footprint(t.shape) })),
    ...objects.map((o) => ({ x: o.x, y: o.y, w: o.w, h: o.h })),
  ];
  const inX = (x: number) => x >= size.w / 2 + 1 && x <= 100 - size.w / 2 - 1;
  const inY = (y: number) => y >= size.h / 2 + 1 && y <= 100 - size.h / 2 - 1;
  for (const y of [22, 40, 58, 76, 90].filter(inY)) {
    for (const x of [14, 32, 50, 68, 86].filter(inX)) {
      const clash = boxes.some((b) => Math.abs(b.x - x) < (b.w + size.w) / 2 + 1 && Math.abs(b.y - y) < (b.h + size.h) / 2 + 1);
      if (!clash) return { x, y };
    }
  }
  // no clear spot left: the one furthest from everything, never on top of a table
  let best = { x: 50, y: 50 }, room = -1;
  for (let y = 8; y <= 92; y += 4) {
    for (let x = 8; x <= 92; x += 4) {
      if (!inX(x) || !inY(y)) continue;
      const gap = Math.min(...boxes.map((bx) => Math.max(Math.abs(bx.x - x) / ((bx.w + size.w) / 2), Math.abs(bx.y - y) / ((bx.h + size.h) / 2))));
      if (gap > room) { room = gap; best = { x, y }; }
    }
  }
  return best;
}

/**
 * One draggable table. Its own component so each table owns its motion
 * values; the drop commits the element's measured centre, never the
 * pointer, so where it was grabbed doesn't matter.
 */
export function TableNode({ table, canvasRef, onMove, announce, children }: {
  table: SeatTable;
  canvasRef: React.RefObject<HTMLDivElement | null>;
  onMove: (x: number, y: number) => void;
  announce: (msg: string) => void;
  children: React.ReactNode;
}) {
  const { t } = useT();
  const ref = useRef<HTMLDivElement>(null);
  const x = useMotionValue(0);
  const y = useMotionValue(0);
  const drop = useDropNotClick();

  const commit = () => {
    const canvas = canvasRef.current;
    const el = ref.current;
    if (!canvas || !el) return;
    const c = canvas.getBoundingClientRect();
    const r = el.getBoundingClientRect();
    const halfW = r.width / 2;
    const halfH = r.height / 2;
    const px = Math.min(c.width - halfW, Math.max(halfW, r.left + halfW - c.left));
    const py = Math.min(c.height - halfH, Math.max(halfH, r.top + halfH - c.top));
    onMove(snapPct((px / c.width) * 100), snapPct((py / c.height) * 100));
    x.set(0);
    y.set(0);
  };

  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.target !== e.currentTarget) return; // a seat inside has its own keys
    const d = arrowDelta(e.key, e.shiftKey);
    if (!d) return;
    e.preventDefault();
    const next = clampToFloor(ref.current, canvasRef.current, table.x + d.dx, table.y + d.dy);
    if (!next) return;
    onMove(next.x, next.y);
    announce(t("se.moved", { name: table.name, x: Math.round(next.x), y: Math.round(next.y) }));
  };

  return (
    <motion.div
      {...drop} drag dragMomentum={false} dragElastic={0.08} onDragEnd={commit} onKeyDown={onKeyDown}
      tabIndex={0} role="group" aria-label={t("se.moveHint", { name: table.name })}
      style={{ left: `${table.x}%`, top: `${table.y}%`, x, y }}
      className="absolute z-10 cursor-grab rounded-full focus-visible:z-30 focus-visible:outline-2 focus-visible:outline-offset-8 focus-visible:outline-[var(--pl-bronze)] active:z-30 active:cursor-grabbing"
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
export type Footprint = { id: string; x: number; y: number; hw: number; hh: number; round?: boolean };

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
  const pts = tables.map((t) => ({ id: t.id, x: (t.x / 100) * floor.w, y: (t.y / 100) * floor.h, hw: t.hw, hh: t.hh, round: !!t.round }));
  type P = (typeof pts)[number];
  /** how far two tables' chairs are inside each other's room, and the way out; round ones pack like coins */
  const clash = (a: P, b: P, gap: number): { x: number; y: number } | null => {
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
    p.x = Math.min(floor.w - p.hw, Math.max(p.hw, p.x));
    p.y = Math.min(floor.h - p.hh, Math.max(p.hh, p.y));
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
