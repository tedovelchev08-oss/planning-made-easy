/**
 * The window on the room: a floor that can be wider than the screen, moved by
 * swiping or by dragging its empty parts, and zoomed by the buttons, by two
 * fingers, or by the wheel with Ctrl held (a trackpad's pinch).
 */
import React, { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Maximize2, Minus, Plus, Scan } from "lucide-react";
import { useT } from "../../lib/i18n";
import type { Size } from "../../lib/floor";

/** below this a chair's letters can't be read, so the room is drawn as a map */
export const FAR = 0.56;
const NEAREST = 1.6;

export function useFloorView(room: Size, phone: boolean, open: boolean, full = false) {
  const frameRef = useRef<HTMLDivElement>(null);
  const [view, setView] = useState<Size>({ w: 1000, h: 640 });
  /** null: as it suits this screen; "fit": the whole room, also as it grows */
  const [chosen, setChosen] = useState<number | "fit" | null>(null);
  /** the point of the room (0 to 1) kept at a point of the window (px); without one, the middle stays the middle */
  const hold = useRef<{ fx: number; fy: number; px?: number; py?: number } | null>(null);
  const middle = useRef({ fx: 0.5, fy: 0.5 });
  const pinching = useRef(false);

  useEffect(() => {
    const el = frameRef.current;
    if (!open || !el || typeof ResizeObserver === "undefined") return;
    const ro = new ResizeObserver(() => setView({ w: el.clientWidth, h: el.clientHeight }));
    ro.observe(el);
    return () => ro.disconnect();
  }, [open]);

  const fit = Math.min(view.w / room.w, view.h / room.h) * 0.995;
  const least = Math.min(fit, 0.5);
  const zoom = chosen === null ? (phone ? 1 : fit >= 0.62 ? Math.min(fit, 1) : 0.8) : chosen === "fit" ? Math.min(fit, 1.2) : Math.min(NEAREST, Math.max(least, chosen));
  /** a small room stands at the top of a phone's window, above the buttons; over the full screen in the middle */
  const top = phone && !full;
  const now = useRef({ zoom, room, view, least, top });
  now.current = { zoom, room, view, least, top };

  /** where a point of the window is in the room; see `top` */
  const under = useCallback((px: number, py: number) => {
    const el = frameRef.current, { zoom, room, view, top } = now.current, w = room.w * zoom, h = room.h * zoom;
    return { fx: ((el?.scrollLeft ?? 0) + px - Math.max(0, (view.w - w) / 2)) / w, fy: ((el?.scrollTop ?? 0) + py - (top ? 0 : Math.max(0, (view.h - h) / 2))) / h };
  }, []);
  const zoomTo = useCallback((next: number | "fit", px?: number, py?: number) => {
    if (px !== undefined && py !== undefined) hold.current = { ...under(px, py), px, py };
    setChosen(next === "fit" ? next : Math.min(NEAREST, Math.max(now.current.least, next)));
  }, [under]);
  /** bring a place of the room, in %, to the middle of the window */
  const [, redraw] = useState(0);
  const lookAt = useCallback((x: number, y: number) => { hold.current = { fx: x / 100, fy: y / 100 }; redraw((n) => n + 1); }, []);

  const drawn = useRef("");
  useLayoutEffect(() => {
    const el = frameRef.current;
    const key = `${open} ${zoom} ${room.w} ${view.w} ${view.h}`;
    if (!open || !el || (key === drawn.current && !hold.current)) return;
    drawn.current = key;
    const at = hold.current ?? middle.current;
    const px = hold.current?.px ?? view.w / 2, py = hold.current?.py ?? view.h / 2;
    hold.current = null;
    el.scrollLeft = at.fx * room.w * zoom - px;
    el.scrollTop = at.fy * room.h * zoom - py;
    middle.current = under(view.w / 2, view.h / 2);
  });

  // two fingers, and the wheel with Ctrl: these must stop the page itself from zooming, so they can't be passive
  useEffect(() => {
    const el = frameRef.current;
    if (!open || !el) return;
    let from: { gap: number; zoom: number } | null = null;
    const two = (e: TouchEvent) => {
      const [a, b] = [e.touches[0], e.touches[1]], r = el.getBoundingClientRect();
      return { gap: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY), px: (a.clientX + b.clientX) / 2 - r.left, py: (a.clientY + b.clientY) / 2 - r.top };
    };
    const start = (e: TouchEvent) => {
      if (e.touches.length === 2) { from = { gap: two(e).gap, zoom: now.current.zoom }; pinching.current = true; } else if (e.touches.length === 1) pinching.current = false;
    };
    const move = (e: TouchEvent) => {
      if (!from || e.touches.length !== 2) return;
      e.preventDefault();
      const p = two(e);
      zoomTo((from.zoom * p.gap) / from.gap, p.px, p.py);
    };
    const end = (e: TouchEvent) => { if (e.touches.length < 2) from = null; };
    const wheel = (e: WheelEvent) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      const r = el.getBoundingClientRect();
      zoomTo(now.current.zoom * Math.exp(-Math.max(-60, Math.min(60, e.deltaY)) * 0.006), e.clientX - r.left, e.clientY - r.top);
    };
    const scroll = () => { if (!hold.current) middle.current = under(now.current.view.w / 2, now.current.view.h / 2); };
    el.addEventListener("touchstart", start, { passive: true });
    el.addEventListener("touchmove", move, { passive: false });
    el.addEventListener("touchend", end);
    el.addEventListener("touchcancel", end);
    el.addEventListener("wheel", wheel, { passive: false });
    el.addEventListener("scroll", scroll, { passive: true });
    return () => {
      el.removeEventListener("touchstart", start);
      el.removeEventListener("touchmove", move);
      el.removeEventListener("touchend", end);
      el.removeEventListener("touchcancel", end);
      el.removeEventListener("wheel", wheel);
      el.removeEventListener("scroll", scroll);
    };
  }, [open, under, zoomTo]);

  /** a mouse takes hold of the empty floor and moves the room */
  const onPointerDown = (e: React.PointerEvent) => {
    const el = frameRef.current;
    if (!el || e.pointerType !== "mouse" || e.button !== 0 || !(e.target as HTMLElement).hasAttribute("data-floor")) return;
    const x = e.clientX + el.scrollLeft, y = e.clientY + el.scrollTop;
    e.preventDefault();
    const move = (m: PointerEvent) => { el.scrollLeft = x - m.clientX; el.scrollTop = y - m.clientY; };
    const up = () => { window.removeEventListener("pointermove", move); window.removeEventListener("pointerup", up); };
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", up);
  };

  const larger = room.w * zoom > view.w + 1 || room.h * zoom > view.h + 1;
  /** how it was before the full screen, to go back to */
  const back = () => { const was = chosen; return () => setChosen(was); };
  return { back, top, frameRef, zoom, zoomTo, lookAt, larger, whole: !larger, atMost: zoom >= NEAREST - 0.001, atLeast: zoom <= least + 0.001, onPointerDown, pinching };
}

/** closer, further, and the whole room: over the full screen, or back into view once it is there */
export function FloorControls({ view, floating, short, onFull }: { view: ReturnType<typeof useFloorView>; floating: boolean; short?: boolean; onFull?: () => void }) {
  const { t } = useT();
  const round = "flex h-11 w-11 items-center justify-center rounded-full transition enabled:hover:bg-tint/6 disabled:opacity-35 enabled:cursor-pointer";
  const el = view.frameRef;
  const step = (by: number) => view.zoomTo(view.zoom * by, (el.current?.clientWidth ?? 0) / 2, (el.current?.clientHeight ?? 0) / 2);
  return (
    <div role="group" aria-label={t("se.zoom")} className={`${floating ? "absolute bottom-full left-3 mb-3" : "shrink-0"} flex items-center rounded-full bg-[var(--pl-card)] p-0.5 text-[var(--pl-ink)] shadow-[0_12px_26px_-14px_rgb(60_40_15/.7)] ring-1 ring-[var(--pl-line)]`}>
      <button type="button" className={round} onClick={() => step(1 / 1.25)} disabled={view.atLeast} aria-label={t("se.zoom.out")}><Minus size={16} strokeWidth={1.6} /></button>
      <span className={`${short ? "sr-only" : ""} w-11 text-center text-[13px] tabular-nums`} aria-live="polite">{Math.round(view.zoom * 100)}%</span>
      <button type="button" className={round} onClick={() => step(1.25)} disabled={view.atMost} aria-label={t("se.zoom.in")}><Plus size={16} strokeWidth={1.6} /></button>
      {onFull ? (
        <button type="button" data-full="" onClick={onFull} className="ml-0.5 flex h-11 items-center gap-2 rounded-full border-l border-[var(--pl-line)] pl-3 pr-4 text-[13.5px] transition hover:bg-tint/6 cursor-pointer">
          <Maximize2 size={14} strokeWidth={1.6} aria-hidden="true" /> {t("se.zoom.fit")}
        </button>
      ) : <button type="button" onClick={() => view.zoomTo("fit")} disabled={view.whole} aria-label={t("se.zoom.fit")} title={t("se.zoom.fit")} className={round}><Scan size={17} strokeWidth={1.6} /></button>}
    </div>
  );
}
