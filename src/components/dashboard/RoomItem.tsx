/**
 * What stands in the room, and how it is pulled: the picture under a table or
 * a thing, and the frame, dots and arrow around what is chosen.
 */
import React, { useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from "react";
import { motion, type MotionValue } from "framer-motion";
import { RotateCw } from "lucide-react";
import { M, type Size } from "../../lib/floor";
import { frameOf, gripsOf, placeOf, pulled, sizeOf, type Grip, type Item } from "../../lib/pulling";
import { onPictures, paintTable, paintThing, picturesIn, roomFor } from "../../lib/roomArt";
import type { RoomLook } from "../../lib/looks";
import { useT } from "../../lib/i18n";

/**
 * What is being pulled, as it is at this moment. It lives outside React's
 * state so that only the table in hand is drawn again, not the whole room.
 */
export interface Draft { get: () => Item | null; set: (v: Item | null) => void; on: (f: () => void) => () => void }
export function useDraft(): Draft {
  const [d] = useState<Draft>(() => {
    let now: Item | null = null;
    const all = new Set<() => void>();
    return { get: () => now, set: (v) => { now = v; all.forEach((f) => f()); }, on: (f) => { all.add(f); return () => { all.delete(f); }; } };
  });
  return d;
}
/** the same thing, or what it is being pulled into */
export function useDrafted(draft: Draft, id: string | undefined): Item | null {
  return useSyncExternalStore(draft.on, () => { const d = draft.get(); return d && placeOf(d).id === id ? d : null; });
}

/** One table or thing, drawn on a canvas of its own; `s` is px to a metre on the screen. */
export function Picture({ item, room, letters, sat, s, faint }: { item: Item; room: RoomLook; letters: string; sat?: number; s: number; faint?: boolean }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const pictures = useSyncExternalStore(onPictures, picturesIn);
  // while the room is being zoomed the drawing is only stretched, and drawn anew once it rests
  const [sharp, setSharp] = useState(s);
  useEffect(() => { if (sharp === s) return; const w = window.setTimeout(() => setSharp(s), 140); return () => window.clearTimeout(w); }, [s, sharp]);
  const box = roomFor(item.table ? { table: item.table } : { thing: item.thing });
  const x = placeOf(item);
  const key = [x.angle, x.look, item.table ? `${item.table.shape}${item.table.capacity}${item.table.name}` : `${item.thing.kind} ${item.thing.w} ${item.thing.h}`, sat, letters, room.floor, room.table, room.chair, room.dance, sharp, pictures].join("|");
  useLayoutEffect(() => {
    const c = ref.current, g = c?.getContext?.("2d");
    if (!c || !g) return;
    const k = sharp * Math.min(2, window.devicePixelRatio || 1);
    c.width = Math.max(1, Math.round(box.w * k));
    c.height = Math.max(1, Math.round(box.h * k));
    g.setTransform(k, 0, 0, k, c.width / 2, c.height / 2);
    g.imageSmoothingQuality = "high";
    if (item.table) paintTable(g, item.table, room, sat); else paintThing(g, item.thing, room, letters);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [key]);
  return <canvas ref={ref} aria-hidden="true" className={`pointer-events-none absolute left-1/2 top-1/2 max-w-none -translate-x-1/2 -translate-y-1/2 transition-opacity ${faint ? "opacity-50" : ""}`} style={{ width: box.w * s, height: box.h * s }} />;
}

/**
 * Around what is chosen: its frame, dots to pull it by and an arrow to turn
 * it. They lie above the whole room, so a dance floor under the tables can
 * be pulled too, and go along when it is carried (`carry`).
 * The same by keyboard: + and − for its size, R to turn it.
 */
export function Handles({ item, room, floor, s, seated, red, draft, carry, canvasRef, onDone }: {
  item: Item;
  room: RoomLook | undefined;
  floor: Size;
  /** px to a metre on the screen */
  s: number;
  seated: number;
  red: boolean;
  draft: Draft;
  carry: { x: MotionValue<number>; y: MotionValue<number> };
  canvasRef: React.RefObject<HTMLDivElement | null>;
  onDone: (next: Item) => void;
}) {
  const { t } = useT();
  const now = useDrafted(draft, placeOf(item).id) ?? item;
  const held = useRef<(() => void) | null>(null);
  const [pulling, setPulling] = useState(false);
  useEffect(() => () => held.current?.(), []);

  const start = (grip: Grip) => (e: React.PointerEvent) => {
    if (e.button !== 0 || held.current) return;
    e.preventDefault();
    e.stopPropagation();
    const box = canvasRef.current?.getBoundingClientRect(), id = e.pointerId, from = { x: e.clientX, y: e.clientY };
    if (!box) return;
    const at = placeOf(item), px = box.width / (floor.w / M);
    const mid = { x: box.left + (at.x / 100) * box.width, y: box.top + (at.y / 100) * box.height };
    let went = false;
    const move = (m: PointerEvent) => {
      if (m.pointerId !== id) return;
      if (!went && Math.hypot(m.clientX - from.x, m.clientY - from.y) < 4) return;
      if (!went) setPulling(true);
      went = true;
      const next = pulled(item, grip, (m.clientX - mid.x) / px, (m.clientY - mid.y) / px, { room, floor, s, seated });
      if (JSON.stringify(next) !== JSON.stringify(draft.get() ?? item)) draft.set(next);
    };
    const end = (m: PointerEvent, keep: boolean) => {
      if (m.pointerId !== id) return;
      held.current?.();
      const next = draft.get();
      if (keep && next) onDone(next);
      // the arrow also turns with a tap
      else if (keep && !went && grip.does === "turn") onDone(turnedBy(item, 45));
      draft.set(null);
    };
    const up = (m: PointerEvent) => end(m, true), lost = (m: PointerEvent) => end(m, false);
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
    window.addEventListener("pointercancel", lost);
    held.current = () => {
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
      window.removeEventListener("pointercancel", lost);
      held.current = null;
      setPulling(false);
    };
  };

  const at = placeOf(now), f = frameOf(now, room), size = sizeOf(now, room), line = red ? "var(--color-no-dot)" : "#c9a86a";
  const turn = `rotate(${at.angle ?? 0}deg)`;
  return (
    <motion.div className="pointer-events-none absolute z-40" style={{ left: `${at.x}%`, top: `${at.y}%`, x: carry.x, y: carry.y }}>
      <div style={{ transform: turn }}>
        <span aria-hidden="true" className={`absolute border-[1.5px] ${f.circle ? "rounded-full" : "rounded-[4px]"}`} style={{ left: -f.side * s, top: -f.up * s, width: f.side * 2 * s, height: (f.up + f.down) * s, borderColor: line, boxShadow: "0 0 0 1px rgb(15 14 13 / .25)" }} />
        {gripsOf(now, room, s, floor).map((g) => (
          <span
            key={`${g.does}${g.sx}${g.sy}`} data-grip={g.does} aria-hidden="true" onPointerDown={start(g)}
            className="pointer-events-auto absolute flex h-10 w-10 -translate-x-1/2 -translate-y-1/2 touch-none items-center justify-center [@media(pointer:fine)]:h-7 [@media(pointer:fine)]:w-7"
            style={{ left: g.x * s, top: g.y * s, cursor: g.does === "turn" ? "grab" : g.sx && g.sy ? (g.sx === g.sy ? "nwse-resize" : "nesw-resize") : g.sx ? "ew-resize" : "ns-resize" }}
          >
            {g.does === "turn"
              ? <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-[var(--pl-onyx)] text-[var(--pl-gold)] shadow-[0_2px_8px_rgb(0_0_0/.35)]"><RotateCw size={15} strokeWidth={1.8} /></span>
              : <span className="h-3.5 w-3.5 shrink-0 rounded-full bg-[var(--pl-ivory)] shadow-[0_1px_4px_rgb(0_0_0/.45)] ring-[1.5px] ring-[#c9a86a]" />}
          </span>
        ))}
      </div>
      {pulling && (
        <span className="absolute -translate-x-1/2 -translate-y-1/2 whitespace-nowrap rounded-full bg-[var(--pl-onyx)] px-3 py-1 text-[13px] tabular-nums text-[var(--pl-gold)]">{t(`se.size.${size.unit}`, { n: size.n, m: size.m ?? "" })}</span>
      )}
    </motion.div>
  );
}

export const turnedBy = (i: Item, by: number): Item => {
  const angle = (((placeOf(i).angle ?? 0) + by) % 360 + 360) % 360;
  return i.table ? { table: { ...i.table, angle } } : { thing: { ...i.thing, angle } };
};
