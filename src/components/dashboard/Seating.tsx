import { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { AlertTriangle, ChevronDown, Lock, Plus, Printer, Search, Trash2, X } from "lucide-react";
import { FloorObject, FloorObjectKind, Guest, SeatTable, TableShape, TABLE_SKINS, VENUE_KINDS, initials, venueKind } from "../../lib/data";
import { mealName as nameOfMeal } from "../../lib/menu";
import { useApp } from "../../lib/store";
import { useT } from "../../lib/i18n";
import { PLANS, can } from "../../lib/plans";
import { playChime } from "../../lib/sound";
import { chairs, companions, familyOf, freeChairs, keptApart, seatGuests, seatingNotes, sitsAt } from "../../lib/seating";
import { putBack } from "../../lib/storeData";
import { SEAT, newTables, freeSpot, objectIn, roomSize, tableReach, tableSize, ROOM } from "../../lib/floor";
import { Field, Modal, inputCls, selectCls } from "../ui";
import { FAR, FloorControls, useFloorView } from "./SeatingRoom";
import SeatingSheet from "./SeatingSheet";

/**
 * Seating: the room coming together.
 *
 * Three views of one plan. The room (the floor seen from above) leads on a
 * laptop; table cards lead on a phone, where a whole floor is too small to
 * work on; the board is the A-to-Z "find your seat" list, which is also
 * what the venue gets. In every view you pick a guest, then a seat or a
 * table: no dragging needed, so it works the same with a thumb, a mouse
 * or a keyboard (dragging still works on a laptop).
 */
import { CoupleRings, SHAPES, SKIN, TableName, TableNode, VenueNode, firstName, roomLayout, skinOf, snapPct } from "./SeatingParts";

type View = "room" | "tables" | "board";

function useIsPhone() {
  const [phone, setPhone] = useState(() => typeof window !== "undefined" && !!window.matchMedia?.("(max-width: 899px)").matches);
  useEffect(() => {
    const mq = window.matchMedia?.("(max-width: 899px)");
    if (!mq) return;
    const on = () => setPhone(mq.matches);
    mq.addEventListener?.("change", on);
    return () => mq.removeEventListener?.("change", on);
  }, []);
  return phone;
}

export default function Seating() {
  const { db, setDb, toast, openUpgrade } = useApp();
  const { t } = useT();
  /** t, for the parts below where t names a table */
  const tr = t;
  const phone = useIsPhone();
  const [view, setView] = useState<View>(() => (typeof window !== "undefined" && window.matchMedia?.("(max-width: 899px)").matches ? "tables" : "room"));
  const canvasRef = useRef<HTMLDivElement>(null);
  /** the room at 100%: it grows with the tables, and is the same on every screen */
  const floor = useMemo(() => roomSize(db.tables, db.venueObjects ?? []), [db.tables, db.venueObjects]);
  const win = useFloorView(floor, phone, view === "room");
  const { zoom, lookAt } = win;
  const [q, setQ] = useState("");
  /** the guest picked to seat next: then tap a seat or a table */
  const [picked, setPicked] = useState<string | null>(null);
  const [seatPicker, setSeatPicker] = useState<{ tableId: string; seat: number } | null>(null);
  const [pickerQ, setPickerQ] = useState("");
  const [tableOpen, setTableOpen] = useState<string | null>(null);
  const [settings, setSettings] = useState<SeatTable | null>(null);
  const [venueEdit, setVenueEdit] = useState<FloorObject | null>(null);
  const [addOpen, setAddOpen] = useState(false);
  /** a removed table, kept for a few seconds so it can come back */
  const [undo, setUndo] = useState<{ table: SeatTable; seats: { id: string; seat: number | null }[] } | null>(null);
  const [liveMsg, setLiveMsg] = useState("");
  /** the seat just filled, for its small settling moment */
  const [justSeated, setJustSeated] = useState<string | null>(null);
  useEffect(() => {
    if (!justSeated) return;
    const t = window.setTimeout(() => setJustSeated(null), 1200);
    return () => window.clearTimeout(t);
  }, [justSeated]);
  const { partnerA, partnerB } = db.wedding;

  useEffect(() => {
    if (!undo) return;
    const t = window.setTimeout(() => setUndo(null), 9000);
    return () => window.clearTimeout(t);
  }, [undo]);

  const confirmed = useMemo(() => db.guests.filter((g) => g.rsvp === "confirmed"), [db.guests]);
  const toPlace = useMemo(() => confirmed.filter((g) => !g.table || !db.tables.some((x) => x.id === g.table)), [confirmed, db.tables]);
  const shown = useMemo(() => {
    const needle = q.trim().toLowerCase();
    const family = new Map(toPlace.map((g) => [g.id, familyOf(g, db.guests)]));
    // a family stands together in the list, and is found by its name
    return toPlace.filter((g) => !needle || g.name.toLowerCase().includes(needle) || family.get(g.id)!.toLowerCase().includes(needle))
      .map((g, i) => ({ g, i })).sort((a, b) => {
        const fa = family.get(a.g.id)!, fb = family.get(b.g.id)!;
        return fa && fb ? fa.localeCompare(fb) || a.i - b.i : fa ? -1 : fb ? 1 : a.i - b.i;
      }).map((x) => x.g);
  }, [toPlace, q, db.guests]);
  const notes = useMemo(() => seatingNotes(db.tables, db.guests), [db.tables, db.guests]);
  const seatedCount = confirmed.length - toPlace.length;
  /** guests coming who would find no empty chair, and the round tables that would seat them */
  const short = Math.max(0, toPlace.length - db.tables.reduce((n, x) => n + freeChairs(x, db.guests).length, 0));
  const missing = Math.ceil(short / 8);
  const pickedGuest = picked ? db.guests.find((g) => g.id === picked) ?? null : null;
  const guestsAt = (tableId: string) => db.guests.filter((g) => sitsAt(g, tableId));
  const isSweet = (t: SeatTable) => t.shape === "sweetheart";

  /** said once a guest sits down: who they were to be kept from, or who they came with and isn't seated yet */
  const sayOfSeat = (g: Guest, tb: SeatTable, seat: number) => {
    const near = keptApart(g, db.guests).find((x) => sitsAt(x, tb.id));
    if (near) { toast(t("se.apart.warn", { a: g.name, b: near.name }), t("se.apart.warn.body"), "warn"); return; }
    const mine = companions(g, db.guests).map((x) => x.id);
    const rest = toPlace.filter((x) => mine.includes(x.id));
    const after = db.guests.map((x) => (x.id === g.id ? { ...x, table: tb.id, seat } : x));
    if (!rest.length || freeChairs(tb, after).length < rest.length) { toast(`${g.name} → ${tb.name}`, t("se.seatN", { n: seat + 1 })); return; }
    toast(`${g.name} → ${tb.name}`, rest.length === 1 ? t("se.family.one", { name: rest[0].name }) : t("se.family.rest", { n: rest.length }), "success", {
      label: t("se.family.seat"),
      run: () => setDb((d) => ({ ...d, guests: seatGuests(d.guests, d.tables, d.guests.filter((x) => !x.table && x.rsvp === "confirmed" && companions(d.guests.find((y) => y.id === g.id || (y.name === g.name && y.table === tb.id)) ?? g, d.guests).some((y) => y.id === x.id)).map((x) => x.id), d.tables.find((x) => x.id === tb.id || x.name === tb.name)?.id ?? tb.id).guests })),
    });
  };

  /** seat a guest: at a given seat if it's free, otherwise the lowest free one */
  const assign = (guestId: string, tableId: string, seat?: number) => {
    const tb = db.tables.find((x) => x.id === tableId);
    const guest = db.guests.find((x) => x.id === guestId);
    if (!tb || !guest) return;
    if (isSweet(tb)) { toast(t("se.yours"), t("se.yours.body", { a: partnerA, b: partnerB }), "info"); return; }
    const free = freeChairs(tb, db.guests, [guestId]);
    const next = seat !== undefined && free.includes(seat) ? seat : free[0];
    if (next === undefined) { toast(t("se.full", { table: tb.name }), t("se.full.body"), "warn"); return; }
    setDb((d) => ({ ...d, guests: d.guests.map((g) => (g.id === guestId ? { ...g, table: tableId, seat: next ?? null } : g)) }));
    playChime("place");
    setPicked(null);
    setJustSeated(guestId);
    setLiveMsg(t("se.seatedLive", { name: guest.name, table: tb.name, n: next + 1 }));
    sayOfSeat(guest, tb, next);
  };

  const unassign = (guestId: string) => {
    const g = db.guests.find((x) => x.id === guestId);
    setDb((d) => ({ ...d, guests: d.guests.map((x) => (x.id === guestId ? { ...x, table: null, seat: null } : x)) }));
    toast(t("se.backOnList", { name: g?.name ?? t("se.guest") }), undefined, "info", g && {
      label: t("se.undo"),
      run: () => setDb((d) => ({ ...d, guests: d.guests.map((x) => (x.id === guestId && !x.table ? { ...x, table: g.table, seat: g.seat } : x)) })),
    });
  };

  const addTable = (shape: TableShape) => {
    // the name is the couple's from here on: written in their language, then theirs to change
    const [tb] = newTables(1, shape, drawnTables, db.venueObjects ?? [], (n) => (shape === "round" || shape === "rect" ? t("se.new.table", { n }) : shape === "head" ? t("se.new.head") : t("se.new.sweetheart")));
    setDb((d) => ({ ...d, tables: [...d.tables, tb] }));
    setAddOpen(false);
    lookAt(tb.x, tb.y);
    toast(t("se.added", { name: tb.name }), view === "room" ? t("se.added.table") : undefined);
  };

  /** as many round tables as the guests without a chair need */
  const addMissing = () => {
    const more = newTables(missing, "round", drawnTables, db.venueObjects ?? [], (n) => t("se.new.table", { n }));
    const ids = new Set(more.map((x) => x.id));
    // told apart by place, since a saved table is given a new id
    const isNew = (x: SeatTable) => ids.has(x.id) || more.some((m) => m.name === x.name && m.x === x.x && m.y === x.y);
    setDb((d) => ({ ...d, tables: [...d.tables, ...more] }));
    toast(more.length === 1 ? t("se.added", { name: more[0].name }) : t("se.added.n", { n: more.length }), undefined, "success", {
      label: t("se.undo"),
      run: () => setDb((d) => ({ ...d, tables: d.tables.filter((x) => !isNew(x) || d.guests.some((g) => g.table === x.id)) })),
    });
  };

  const addVenueObject = (kind: FloorObjectKind) => {
    const meta = venueKind(kind);
    const o: FloorObject = { id: `vo-${Date.now()}`, kind, label: "", w: meta.w, h: meta.h, ...freeSpot({ w: (meta.w / 100) * ROOM.w, h: (meta.h / 100) * ROOM.h }, drawnTables, db.venueObjects ?? [], roomSize(db.tables, [...(db.venueObjects ?? []), meta])) };
    setDb((d) => ({ ...d, venueObjects: [...(d.venueObjects ?? []), o] }));
    setAddOpen(false);
    if (view !== "room") setView("room");
    lookAt(o.x, o.y);
    toast(t("se.added", { name: t(`se.obj.${kind}`) }), t("se.added.object"));
  };

  const removeTable = (tb: SeatTable) => {
    const seats = db.guests.filter((g) => g.table === tb.id).map((g) => ({ id: g.id, seat: g.seat }));
    setDb((d) => ({ ...d, tables: d.tables.filter((x) => x.id !== tb.id), guests: d.guests.map((g) => (g.table === tb.id ? { ...g, table: null, seat: null } : g)) }));
    setUndo({ table: tb, seats });
    setSettings(null);
    setTableOpen(null);
  };
  const restoreTable = () => {
    if (!undo) return;
    const back = new Map(undo.seats.map((s) => [s.id, s.seat]));
    setDb((d) => ({
      ...d,
      tables: [...d.tables, undo.table],
      guests: d.guests.map((g) => (back.has(g.id) && !g.table ? { ...g, table: undo.table.id, seat: back.get(g.id) ?? null } : g)),
    }));
    toast(t("se.isBack", { name: undo.table.name }));
    setUndo(null);
  };

  const moveVenueObject = (id: string) => (x: number, y: number) =>
    !win.pinching.current && setDb((d) => ({ ...d, venueObjects: d.venueObjects.map((o) => (o.id === id ? { ...o, x, y } : o)) }));
  /**
   * A table stays where it's put down. The room is drawn with its tables
   * nudged apart, so what is saved is the room as it then looks, every table
   * that made way included: otherwise the next move starts from places nobody
   * has seen, and the whole room shifts.
   */
  const moveTable = (id: string) => (x: number, y: number) => {
    if (win.pinching.current) return; // two fingers on a table zoom, they don't carry it off
    const { at } = roomLayout((sc) => footprints(sc, new Map(placed).set(id, { x, y })), floor, baseScale, minScale, id);
    setDb((d) => ({
      ...d,
      tables: d.tables.map((t) => {
        const p = at.get(t.id);
        if (!p || (Math.abs(p.x - t.x) < 0.05 && Math.abs(p.y - t.y) < 0.05)) return t;
        return { ...t, x: snapPct(p.x), y: snapPct(p.y) };
      }),
    }));
  };

  const footprints = (sc: number, at?: Map<string, { x: number; y: number }>) => db.tables.map((t) => {
    const r = tableReach(t), p = at?.get(t.id) ?? t;
    return { id: t.id, x: p.x, y: p.y, hw: r.hw * sc, hh: r.hh * sc, round: t.shape === "round" };
  });
  // the floor has room for its tables; only a corner crammed by hand draws them a little smaller
  const baseScale = 1, minScale = 0.8;
  const layout = useMemo(() => roomLayout((sc) => footprints(sc), floor, baseScale, minScale),
  // eslint-disable-next-line react-hooks/exhaustive-deps
  [db.tables, floor.w, floor.h]);
  const scale = layout.scale * zoom;
  const placed = layout.at;
  /** the tables where they are drawn, which is where a new one must fit in */
  const drawnTables = db.tables.map((t) => ({ ...t, ...(placed.get(t.id) ?? {}) }));
  /** the whole of a big room at once: a map of table names, its chairs dots */
  const far = zoom < FAR;

  // a room wider than the screen opens on its tables, not on an empty corner of the floor
  const framed = useRef(false);
  useEffect(() => {
    if (view !== "room") { framed.current = false; return; }
    if (framed.current || placed.size === 0) return;
    const pts = [...placed.values()];
    lookAt(pts.reduce((a, p) => a + p.x, 0) / pts.length, pts.reduce((a, p) => a + p.y, 0) / pts.length);
    framed.current = true;
  }, [view, placed, lookAt]);

  const seatPositions = (t: SeatTable, size: { w: number; h: number }, n: number) => {
    const pts: { x: number; y: number }[] = [];
    if (t.shape === "round") {
      const r = size.w / 2 + 16 + SEAT / 2 - 2;
      for (let i = 0; i < n; i++) {
        const a = (i / n) * Math.PI * 2 - Math.PI / 2;
        pts.push({ x: size.w / 2 + Math.cos(a) * r - SEAT / 2, y: size.h / 2 + Math.sin(a) * r - SEAT / 2 });
      }
    } else {
      const top = Math.ceil(n / 2);
      for (let i = 0; i < top; i++) pts.push({ x: ((i + 0.5) / top) * size.w - SEAT / 2, y: -SEAT - 4 });
      for (let i = 0; i < n - top; i++) pts.push({ x: ((i + 0.5) / (n - top)) * size.w - SEAT / 2, y: size.h + 4 });
    }
    return pts;
  };

  const pickerTable = seatPicker ? db.tables.find((t) => t.id === seatPicker.tableId) : null;
  const openTable = tableOpen ? db.tables.find((t) => t.id === tableOpen) ?? null : null;
  const assignable = useMemo(() => {
    const needle = pickerQ.trim().toLowerCase();
    return confirmed.filter((g) => !needle || g.name.toLowerCase().includes(needle));
  }, [confirmed, pickerQ]);

  /** seat chosen from the picker: seat this guest exactly here; whoever held it goes back to the list */
  const seatHere = (g: Guest, tableId: string, seat: number) => {
    const tb = db.tables.find((x) => x.id === tableId);
    if (!tb) return;
    const there = chairs(tb, db.guests)[seat];
    const holder = there && there.id !== g.id ? there : undefined;
    setDb((d) => ({
      ...d,
      guests: d.guests.map((x) => {
        if (holder && x.id === holder.id) return { ...x, table: null, seat: null };
        if (x.id === g.id) return { ...x, table: tableId, seat };
        return x;
      }),
    }));
    playChime("place");
    setJustSeated(g.id);
    sayOfSeat(g, tb, seat);
    setSeatPicker(null);
    setPicked(null);
  };

  const onSeat = (t: SeatTable, i: number, holder: Guest | undefined) => {
    if (pickedGuest && !holder) { assign(pickedGuest.id, t.id, i); return; }
    setSeatPicker({ tableId: t.id, seat: i });
    setPickerQ("");
  };

  const print = () => (can(db.plan, "exports") ? window.print() : openUpgrade("exports"));
  const quiet = "inline-flex h-10 items-center gap-2 rounded-[2px] border border-[var(--pl-line)] bg-[var(--pl-card)] px-3.5 text-[13.5px] transition hover:border-tint/30 cursor-pointer";
  const sideName = (p: Guest["party"]) => (p === "A" ? t("se.side", { name: partnerA }) : p === "B" ? t("se.side", { name: partnerB }) : t("se.bothSides"));
  const sideOf = (g: Guest) => sideName(g.party);
  const mealName = (m: string | null | undefined) => nameOfMeal(m, t);
  const everyone = confirmed.length > 0 && toPlace.length === 0;

  /* ------------------------------ pieces ------------------------------ */

  /** one guest waiting for a seat: tap to pick, drag on a laptop */
  const guestChip = (g: Guest, compact = false) => {
    const on = picked === g.id;
    return (
      <button
        key={g.id}
        type="button"
        draggable={!phone}
        onDragStart={(e) => e.dataTransfer.setData("text/plain", g.id)}
        onClick={() => setPicked(on ? null : g.id)}
        aria-pressed={on}
        className={`flex shrink-0 items-center gap-2.5 text-left transition cursor-pointer ${compact ? "h-11 rounded-full px-4 text-[14px]" : "w-full px-5 py-2.5 text-[14.5px]"} ${
          on ? "bg-act text-on-act" : compact ? "bg-[var(--pl-card)] ring-1 ring-[var(--pl-line)] hover:ring-tint/30" : "hover:bg-tint/4"
        }`}
      >
        {!compact && (
          <span className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-[11px] font-medium ${on ? "bg-[var(--pl-gold)] text-[var(--pl-onyx)]" : "bg-patch text-patch-ink"}`} aria-hidden="true">
            {g.plusOneOf ? "+1" : initials(g.name)}
          </span>
        )}
        <span className="min-w-0 flex-1 truncate">{g.name}{!compact && g.household && <span className={`block truncate text-[12.5px] ${on ? "text-count" : "text-[var(--pl-ink-2)]"}`}>{g.household}</span>}</span>
        {!compact && g.dietary && <span className={`shrink-0 font-accent text-[14px] italic ${on ? "text-count" : "text-patch-ink-2"}`}>{g.dietary.toLowerCase()}</span>}
      </button>
    );
  };

  /** the list of guests still to place, grouped by side */
  const toPlaceList = (
    <section className="pl-card flex min-h-0 flex-col" aria-labelledby="toplace-h">
      <div className="px-5 pb-3 pt-5">
        <h2 id="toplace-h" className="flex items-baseline justify-between font-display text-[26px] leading-none">
          {t("se.toPlace")} <span className="font-sans text-[13px] tabular-nums text-[var(--pl-ink-2)]">{toPlace.length}</span>
        </h2>
        <div className="relative mt-3">
          <Search size={15} strokeWidth={1.6} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--pl-ink-2)]" />
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("se.find")} aria-label={t("se.find.aria")}
            className="h-11 w-full rounded-[2px] border border-[var(--pl-line)] bg-transparent pl-9 pr-3 text-[14px] outline-none placeholder:text-tint/50 focus-visible:border-bronze" />
        </div>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto pb-3">
        {toPlace.length === 0 ? (
          <p className="px-5 py-4 text-[14.5px] text-[var(--pl-ink-2)]">{t("se.list.allSeated")}</p>
        ) : shown.length === 0 ? (
          <p className="px-5 py-4 text-[14.5px] text-[var(--pl-ink-2)]">{t("se.list.noMatch")}</p>
        ) : (
          (["A", "B", "S"] as const).map((p) => {
            const list = shown.filter((g) => g.party === p);
            if (!list.length) return null;
            return (
              <div key={p}>
                <p className="px-5 pb-1 pt-3 text-[13px] text-[var(--pl-ink-2)]">{sideName(p)}</p>
                {list.map((g) => guestChip(g))}
              </div>
            );
          })
        )}
      </div>
      <p className="border-t border-[var(--pl-line)] px-5 py-3 text-[13px] leading-snug text-[var(--pl-ink-2)]">
        {pickedGuest ? t("se.list.nowTap", { name: firstName(pickedGuest.name) }) : t("se.list.hint")}
      </p>
    </section>
  );

  /** a table drawn on the floor */
  const tableOnFloor = (t: SeatTable) => {
    const at = guestsAt(t.id);
    const size = tableSize(t);
    const sweet = isSweet(t);
    const over = at.length > t.capacity;
    // everyone sat here gets a chair to be seen in, numbered or not
    const sat = sweet ? [] : chairs(t, db.guests);
    const seats = seatPositions(t, size, sat.length);
    const skin = SKIN[skinOf(t)];
    const hot = !!pickedGuest && !sweet && at.length < t.capacity;
    return (
      <TableNode key={t.id} table={{ ...t, ...(placed.get(t.id) ?? {}) }} pinching={win.pinching} canvasRef={canvasRef} onMove={moveTable(t.id)} announce={setLiveMsg}>
        <div style={{ width: size.w * scale, height: size.h * scale }}>
          <div style={{ width: size.w, height: size.h, transform: `scale(${scale})`, transformOrigin: "0 0" }}>
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => { e.preventDefault(); const id = e.dataTransfer.getData("text/plain"); if (id) assign(id, t.id); }}
            className={`relative transition-shadow ${t.shape === "round" ? "rounded-full" : "rounded-[6px]"}`}
            style={{
              width: size.w, height: size.h,
              background: sweet ? "linear-gradient(145deg,#1c1a17,#0f0e0d)" : skin.surface,
              boxShadow: `0 0 0 ${hot ? 2 : 1}px ${hot ? "#c9a86a" : over ? "var(--color-no-dot)" : sweet ? "rgb(201 168 106 / .55)" : skin.ring}, 0 16px 26px -18px rgb(60 40 15 / .55), inset 0 1px 0 var(--table-shine)`,
            }}
          >
            <button
              type="button"
              onClick={() => (pickedGuest && !sweet ? assign(pickedGuest.id, t.id) : setTableOpen(t.id))}
              aria-label={pickedGuest && !sweet ? tr("se.seatAt", { guest: pickedGuest.name, table: t.name }) : tr(over ? "se.openTable.over" : "se.openTable", { table: t.name, n: at.length, cap: t.capacity })}
              className={`absolute flex flex-col ${far ? "inset-1" : "inset-3"} items-center justify-center text-center cursor-pointer ${t.shape === "round" ? "rounded-full" : "rounded-[4px]"}`}
            >
              {sweet ? (
                <>
                  <CoupleRings a={partnerA} b={partnerB} />
                  <span className="mt-1 font-accent text-[13px] italic text-[var(--pl-gold)]">{partnerA} &amp; {partnerB}</span>
                </>
              ) : (
                <>
                  <span className="max-w-full truncate font-display leading-tight" style={{ color: skin.ink, fontSize: far ? 27 : 19 }}><TableName name={t.name} /></span>
                  <span className="mt-0.5 flex items-center gap-1 tabular-nums" style={{ color: over ? "var(--color-no)" : skin.sub, fontSize: far ? 22 : Math.max(12, Math.min(16, 12 / scale)) }}>
                    {over && <AlertTriangle size={11} aria-hidden="true" />}
                    {tr("se.nOf", { n: at.length, cap: t.capacity })}{over && <span> · {tr("se.tooMany")}</span>}
                  </span>
                </>
              )}
            </button>
            {seats.map((pos, i) => {
              const g = sat[i];
              const extra = i >= t.capacity;
              return (
                <button
                  key={i} type="button"
                  onClick={() => onSeat(t, i, g)}
                  aria-label={g ? `${tr("se.seat.taken", { i: i + 1, table: t.name, name: g.name })}${g.plusOneOf ? ` ${tr("se.seat.plusOne")}` : ""}${g.dietary ? `, ${g.dietary}` : ""}` : pickedGuest ? tr("se.seat.pick", { guest: pickedGuest.name, i: i + 1, table: t.name }) : tr("se.seat.empty", { i: i + 1, table: t.name })}
                  title={g ? `${g.name}${g.dietary ? ` · ${g.dietary}` : ""}` : undefined}
                  className={`absolute z-10 flex items-center justify-center rounded-full text-[11.5px] font-medium transition-transform hover:scale-110 ${g && g.id === justSeated ? "pl-seat-in" : ""} ${phone ? "before:absolute before:-inset-[5px] before:content-['']" : ""} focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-bronze cursor-pointer ${
                    g
                      ? `${extra ? "bg-[#7c2f22] text-[#f6e3dc]" : "bg-seat text-on-seat"} ${g.plusOneOf ? "ring-2 ring-plus-one" : ""}`
                      : hot ? "bg-[rgb(201_168_106/.2)] ring-2 ring-[var(--pl-gold)]" : "bg-seat-free ring-[1.4px] ring-bronze/60"
                  }`}
                  style={{ left: pos.x, top: pos.y, width: SEAT, height: SEAT }}
                >
                  {far ? null : g ? (g.plusOneOf ? "+1" : initials(g.name)) : <Plus size={12} className="text-bronze" aria-hidden="true" />}
                </button>
              );
            })}
          </div>
          </div>
        </div>
      </TableNode>
    );
  };

  const room = (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 lg:h-[calc(100dvh-210px)] lg:min-h-[600px] lg:grid-cols-[290px_minmax(0,1fr)]">
      <div className="hidden min-h-0 lg:flex">{toPlaceList}</div>
      <div className="flex min-h-0 min-w-0 flex-col gap-3">
        <div className={`pl-card relative min-h-0 overflow-hidden ${phone ? "h-[calc(100svh-448px)] min-h-[300px] flex-none" : "flex-1"}`}>
        <div ref={win.frameRef} data-floor="" onPointerDown={win.onPointerDown} tabIndex={win.larger ? 0 : -1} role="region" aria-label={t("se.room")}
          className={`no-scrollbar flex h-full w-full overflow-auto overscroll-contain bg-floor-edge ${win.larger ? "cursor-grab active:cursor-grabbing" : ""}`}>
          <div
            ref={canvasRef}
            data-floor=""
            className={`relative shrink-0 ${phone ? "mx-auto mb-auto" : "m-auto"}`}
            style={{ width: floor.w * zoom, height: floor.h * zoom, background: "var(--floor)", backgroundImage: "radial-gradient(rgb(122 92 40 / .12) 1px, transparent 1.2px), var(--floor)", backgroundSize: "22px 22px, auto" }}
          >
            <p className="sr-only" role="status" aria-live="polite">{liveMsg}</p>
            {(db.venueObjects ?? []).map((o) => (
              <VenueNode key={o.id} obj={o} size={objectIn(o, floor)} zoom={zoom} pinching={win.pinching} canvasRef={canvasRef} onMove={moveVenueObject(o.id)} onOpen={() => setVenueEdit({ ...o })} announce={setLiveMsg} />
            ))}
            {db.tables.map(tableOnFloor)}
          </div>
        </div>
        {phone && <FloorControls view={win} floating />}
        </div>
        <div className="flex items-center justify-between gap-5">
        <p className="flex flex-wrap gap-x-5 gap-y-1 text-[12.5px] text-[var(--pl-ink-2)]">
          <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-seat" aria-hidden="true" /> {t("se.legend.seated")}</span>
          <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full ring-[1.4px] ring-bronze/60" aria-hidden="true" /> {t("se.legend.empty")}</span>
          <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-seat ring-2 ring-plus-one" aria-hidden="true" /> {t("se.plusOne")}</span>
          <span>{phone ? t("se.hint.phone") : t("se.hint.laptop")}{!phone && win.larger && <> {t("se.hint.floor")}</>}</span>
        </p>
        {!phone && <FloorControls view={win} floating={false} />}
        </div>
      </div>
    </div>
  );

  const tables = (
    <div className="grid gap-5 lg:grid-cols-[290px_minmax(0,1fr)]">
      <div className="hidden lg:block lg:max-h-[calc(100dvh-210px)] lg:min-h-0 [&>section]:h-full">{toPlaceList}</div>
      <div className="gap-3 sm:columns-2 xl:columns-3 [&>section]:mb-3 [&>section]:break-inside-avoid">
        {db.tables.map((t) => {
          const at = guestsAt(t.id);
          const sweet = isSweet(t);
          const over = at.length > t.capacity;
          const room = Math.max(0, t.capacity - at.length);
          const canTake = !!pickedGuest && !sweet && room > 0;
          return (
            <section
              key={t.id} className={`pl-card flex flex-col transition-shadow ${canTake ? "shadow-[0_0_0_2px_#c9a86a]" : over ? "shadow-[0_0_0_1.5px_var(--color-no-dot)]" : ""}`}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => { e.preventDefault(); const id = e.dataTransfer.getData("text/plain"); if (id) assign(id, t.id); }}
              aria-label={t.name}
            >
              <div className="flex items-baseline justify-between gap-3 px-5 pt-5">
                <h3 className="truncate font-display text-[26px] leading-none"><TableName name={t.name} /></h3>
                <span className={`shrink-0 text-[13px] tabular-nums ${over ? "text-no" : "text-[var(--pl-ink-2)]"}`}>{sweet ? tr("se.twoOfYou") : tr("se.nOf", { n: at.length, cap: t.capacity })}</span>
              </div>
              {!sweet && (
                <div className="mx-5 mt-3 flex gap-[3px]" aria-hidden="true">
                  {Array.from({ length: Math.max(t.capacity, at.length) }, (_, i) => (
                    <span key={i} className={`h-[4px] flex-1 rounded-full ${i < at.length ? (i >= t.capacity ? "bg-no-dot" : "bg-bronze") : "bg-tint/10"}`} />
                  ))}
                </div>
              )}
              <ul className="mt-2 flex-1 px-2 pb-2">
                {sweet ? (
                  <li className="flex items-center gap-3 px-3 py-2"><CoupleRings a={partnerA} b={partnerB} /><span className="font-accent text-[16px] italic text-[var(--pl-ink-2)]">{partnerA} &amp; {partnerB}</span></li>
                ) : at.map((g) => (
                  <li key={g.id} className={`group flex items-center gap-2 rounded-[2px] px-3 py-1.5 hover:bg-tint/3 ${g.id === justSeated ? "pl-row-in" : ""}`}>
                    <span className="min-w-0 flex-1 truncate text-[14.5px]">{g.name}</span>
                    {g.dietary && <span className="shrink-0 font-accent text-[14px] italic text-patch-ink-2">{g.dietary.toLowerCase()}</span>}
                    <button type="button" onClick={() => unassign(g.id)} aria-label={tr("se.takeOffAt", { guest: g.name, table: t.name })} className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full text-[var(--pl-ink-2)] transition hover:bg-tint/6 hover:text-[var(--pl-ink)] sm:opacity-0 sm:group-hover:opacity-100 sm:focus-visible:opacity-100 cursor-pointer">
                      <X size={15} strokeWidth={1.6} />
                    </button>
                  </li>
                ))}
              </ul>
              {!sweet && (
                <div className="flex items-center gap-2 border-t border-[var(--pl-line)] px-3 py-2">
                  {canTake ? (
                    <button type="button" onClick={() => assign(pickedGuest!.id, t.id)} className="h-11 flex-1 rounded-[2px] bg-act px-4 text-[14px] text-on-act cursor-pointer">
                      {tr("se.seatHere", { name: firstName(pickedGuest!.name) })}
                    </button>
                  ) : (
                    <span className="flex-1 px-2 text-[13px] text-[var(--pl-ink-2)]">{over ? tr("se.over", { n: at.length - t.capacity }) : room ? tr("se.roomFor", { n: room }) : tr("se.isFull")}</span>
                  )}
                  <button type="button" onClick={() => setSettings({ ...t })} className="h-11 rounded-[2px] px-3 text-[13.5px] text-bronze underline underline-offset-4 cursor-pointer">{tr("se.edit")}</button>
                </div>
              )}
            </section>
          );
        })}
      </div>
    </div>
  );

  // the A-to-Z board guests read at the door, and the quickest place to fix one name
  const board = (() => {
    const bySurname = [...confirmed].sort((a, b) => (a.name.split(" ").slice(-1)[0] ?? "").localeCompare(b.name.split(" ").slice(-1)[0] ?? "") || a.name.localeCompare(b.name));
    const letters = new Map<string, Guest[]>();
    for (const g of bySurname) {
      const L = (g.name.split(" ").slice(-1)[0]?.[0] ?? "#").toUpperCase();
      letters.set(L, [...(letters.get(L) ?? []), g]);
    }
    return (
      <section className="pl-card relative px-5 py-7 sm:px-10" aria-label={t("se.board")}>
        <span className="pointer-events-none absolute inset-2.5 border border-bronze/30" aria-hidden="true" />
        <h2 className="text-center font-display text-[34px] leading-none">{t("se.board.a")} <i className="font-accent text-[0.62em] text-bronze">{t("se.board.b")}</i> {t("se.board.c")}</h2>
        <p className="mt-2 text-center font-accent text-[17px] italic text-[var(--pl-ink-2)]">{db.wedding.names}</p>
        <div className="mt-7 gap-10 sm:columns-2 xl:columns-3">
          {[...letters.entries()].map(([L, list]) => (
            <div key={L} className="mb-4 break-inside-avoid">
              <p className="font-display text-[26px] leading-none text-bronze">{L}</p>
              <ul className="mt-1">
                {list.map((g) => {
                  const surname = g.name.split(" ").slice(-1)[0];
                  const given = g.name.split(" ").slice(0, -1).join(" ");
                  return (
                    <li key={g.id} className="flex items-center gap-2 py-1 text-[14.5px]">
                      <span className="shrink-0">{given ? `${surname}, ${given}` : g.name}</span>
                      <span className="min-w-[10px] flex-1 translate-y-[3px] border-b border-dotted border-bronze/50" aria-hidden="true" />
                      <select
                        value={g.table ?? ""} aria-label={t("se.board.tableFor", { name: g.name })}
                        onChange={(e) => (e.target.value ? assign(g.id, e.target.value) : unassign(g.id))}
                        className={`max-w-[150px] shrink-0 cursor-pointer appearance-none rounded-full bg-transparent py-1 text-right outline-none focus-visible:ring-2 focus-visible:ring-bronze ${g.table ? "pr-1 font-accent text-[16px] italic text-bronze" : "border border-dashed border-bronze/60 px-3 text-[13px] text-patch-ink-3"}`}
                      >
                        <option value="">{t("se.board.choose")}</option>
                        {db.tables.filter((x) => !isSweet(x)).map((x) => {
                          const full = g.table !== x.id && freeChairs(x, db.guests).length === 0;
                          return <option key={x.id} value={x.id} disabled={full}>{x.name}{full ? ` · ${t("se.isFull")}` : ""}</option>;
                        })}
                      </select>
                    </li>
                  );
                })}
              </ul>
            </div>
          ))}
        </div>
      </section>
    );
  })();

  return (
    <div className="space-y-5">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-[40px] leading-none sm:text-[46px]">{t("se.title")}</h1>
          <p className="mt-2 text-[15px] text-[var(--pl-ink-2)]">
            {t("se.sub", { seated: seatedCount, total: confirmed.length, tables: db.tables.length })}
            {toPlace.length > 0 && <> · {t("se.sub.left", { n: toPlace.length })}</>}
          </p>
          {short > 0 && (
            <p className="mt-1 flex flex-wrap items-center gap-x-3 text-[15px] text-no-2">
              {t(short === 1 ? "se.short1" : "se.short", { n: short })}
              <button type="button" onClick={addMissing} className="min-h-11 text-bronze underline underline-offset-4 cursor-pointer sm:min-h-8">{missing === 1 ? t("se.short.add1") : t("se.short.add", { n: missing })}</button>
            </p>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-full bg-[var(--pl-card)] p-1 ring-1 ring-[var(--pl-line)]" role="tablist" aria-label={t("se.view")}>
            {(["room", "tables", "board"] as const).map((v) => (
              <button key={v} role="tab" aria-selected={view === v} onClick={() => setView(v)}
                className={`h-9 rounded-full px-3 text-[13.5px] sm:px-4 transition cursor-pointer ${view === v ? "bg-act text-on-act" : "hover:bg-tint/5"}`}>
                {t(`se.view.${v}`)}
              </button>
            ))}
          </div>
          <button onClick={print} aria-label={t("se.print")} className={quiet}><Printer size={15} strokeWidth={1.6} /> <span className="hidden sm:inline">{t("se.print")}</span></button>
          <div className="relative">
            <button onClick={() => setAddOpen((o) => !o)} aria-expanded={addOpen} className="inline-flex h-10 items-center gap-2 rounded-[2px] bg-act px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-on-act transition hover:bg-act-2 cursor-pointer">
              <Plus size={15} strokeWidth={1.8} /> {t("se.add")} <ChevronDown size={14} strokeWidth={1.6} />
            </button>
            <AnimatePresence>
              {addOpen && (
                <>
                  <motion.button className="fixed inset-0 z-30 cursor-default" exit={{ pointerEvents: "none" }} aria-label={t("se.close")} onClick={() => setAddOpen(false)} />
                  <motion.div initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }}
                    className="absolute right-0 z-40 mt-2 w-56 overflow-hidden rounded-[3px] bg-[var(--pl-card)] py-1.5 shadow-[0_18px_40px_-16px_rgb(0_0_0/.45)] ring-1 ring-[var(--pl-line)]">
                    <p className="px-4 pb-1 pt-1.5 text-[12.5px] text-[var(--pl-ink-2)]">{t("se.add.table")}</p>
                    {SHAPES.map((s) => <button key={s} onClick={() => addTable(s)} className="block w-full px-4 py-2.5 text-left text-[14px] hover:bg-tint/5 cursor-pointer">{t(`se.shape.${s}`)}</button>)}
                    <p className="mt-1 border-t border-[var(--pl-line)] px-4 pb-1 pt-2.5 text-[12.5px] text-[var(--pl-ink-2)]">{t("se.add.object")}</p>
                    {VENUE_KINDS.map((v) => <button key={v.id} onClick={() => addVenueObject(v.id)} title={t(`se.obj.${v.id}.hint`)} className="block w-full px-4 py-2.5 text-left text-[14px] hover:bg-tint/5 cursor-pointer">{t(`se.obj.${v.id}`)}</button>)}
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>
        </div>
      </header>

      {/* everyone has a seat: the two rings close */}
      {everyone && (
        <section className="pl-card flex flex-wrap items-center gap-5 px-6 py-5" aria-live="polite">
          <svg width="64" height="40" viewBox="0 0 64 40" aria-hidden="true" className="shrink-0">
            <circle cx="24" cy="20" r="15" fill="none" stroke="#c9a86a" strokeWidth="1.6" />
            <circle cx="40" cy="20" r="15" fill="none" stroke="var(--color-bronze)" strokeWidth="1.6" className="pl-rings-close" />
          </svg>
          <div className="min-w-0 flex-1">
            <p className="font-display text-[28px] leading-none">{t("se.done.title")}</p>
            <p className="mt-1.5 text-[14.5px] text-[var(--pl-ink-2)]">{t("se.done.body", { n: confirmed.length })}</p>
          </div>
          <div className="flex gap-2">
            <button onClick={() => setView("board")} className={quiet}>{t("se.done.board")}</button>
            <button onClick={print} className="inline-flex h-10 items-center gap-2 rounded-[2px] bg-act px-4 text-[13.5px] text-on-act cursor-pointer"><Printer size={15} strokeWidth={1.6} /> {t("se.print")}</button>
          </div>
        </section>
      )}

      {undo && (
        <div className="pl-card flex items-center gap-3 px-5 py-3 text-[14.5px]" role="status">
          <span className="flex-1">{t(undo.seats.length === 0 ? "se.undo.removed" : undo.seats.length === 1 ? "se.undo.removed1" : "se.undo.removedN", { table: undo.table.name, n: undo.seats.length })}</span>
          <button onClick={restoreTable} className="h-10 rounded-[2px] px-3 text-[14px] text-bronze underline underline-offset-4 cursor-pointer">{t("se.undo")}</button>
        </div>
      )}

      {/* what was asked for and the room doesn't show yet */}
      {(notes.clashes.length > 0 || notes.split.length > 0) && (
        <section className="pl-card px-5 py-4" aria-label={t("se.notes")}>
          <ul className="space-y-1.5 text-[14.5px]">
            {notes.clashes.map((c) => (
              <li key={`${c.a.id}-${c.b.id}`} className="flex gap-2.5"><AlertTriangle size={15} strokeWidth={1.6} className="mt-1 shrink-0 text-no" aria-hidden="true" />
                <span>{t("se.note.clash", { a: c.a.name, b: c.b.name, table: c.table.name })} <button type="button" onClick={() => setTableOpen(c.table.id)} className="text-bronze underline underline-offset-4 cursor-pointer">{t("se.note.open")}</button></span></li>
            ))}
            {notes.split.map((f) => <li key={f.family} className="flex gap-2.5 text-[var(--pl-ink-2)]"><span className="w-[15px] shrink-0 text-center" aria-hidden="true">·</span><span>{t("se.note.split", { family: f.family, tables: f.tables.map((x) => x.name).join(", ") })}</span></li>)}
          </ul>
        </section>
      )}

      {view === "room" ? room : view === "tables" ? tables : board}

      {/* phone: who's still to place, always at hand above the tabs */}
      {phone && view !== "board" && toPlace.length > 0 && (
        <div className="fixed inset-x-0 bottom-[68px] z-30 border-t border-[var(--pl-line)] bg-[var(--pl-card)] shadow-[0_-12px_30px_-18px_rgb(0_0_0/.45)]" style={{ marginBottom: "env(safe-area-inset-bottom)" }}>
          <p className="px-4 pt-2.5 text-[13px] text-[var(--pl-ink-2)]">
            {pickedGuest ? <>{t(view === "room" ? "se.tray.seat" : "se.tray.table", { name: pickedGuest.name })} <button onClick={() => setPicked(null)} className="text-bronze underline underline-offset-4">{t("pl.cancel")}</button></> : t("se.tray.idle", { n: toPlace.length })}
          </p>
          <div className="flex items-center gap-2 px-4 pt-2">
            <div className="relative min-w-0 flex-1">
              <Search size={15} strokeWidth={1.6} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--pl-ink-2)]" />
              <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("se.find")} aria-label={t("se.find.aria")}
                className="h-11 w-full rounded-full border border-[var(--pl-line)] bg-transparent pl-9 pr-3 text-[15px] outline-none placeholder:text-tint/50 focus-visible:border-bronze" />
            </div>
          </div>
          <div className="no-scrollbar flex gap-2 overflow-x-auto px-4 pb-3 pt-2">
            {shown.length ? shown.map((g) => guestChip(g, true)) : <span className="py-3 text-[14px] text-[var(--pl-ink-2)]">{t("se.list.noMatch")}</span>}
          </div>
        </div>
      )}
      {phone && view !== "board" && toPlace.length > 0 && <div className="h-40" aria-hidden="true" />}

      {/* one table, opened: who sits there */}
      <Modal open={!!openTable} onClose={() => setTableOpen(null)} label={openTable?.name ?? t("se.table")}>
        {openTable && (() => {
          const at = guestsAt(openTable.id);
          const sweet = isSweet(openTable);
          return (
            <div className="p-7 sm:p-8">
              <div className="flex items-baseline justify-between gap-3">
                <h2 className="font-display text-[30px] leading-none text-ink"><TableName name={openTable.name} /></h2>
                <span className="text-[13.5px] text-ink-2">{sweet ? t("se.twoOfYou") : t("se.nOf", { n: at.length, cap: openTable.capacity })}</span>
              </div>
              {sweet ? (
                <div className="mt-5 flex items-center gap-3"><CoupleRings a={partnerA} b={partnerB} /><span className="font-accent text-[17px] italic text-ink-2">{t("se.keptFor", { a: partnerA, b: partnerB })}</span></div>
              ) : (
                <ul className="mt-4 divide-y divide-ink/10">
                  {at.length === 0 && <li className="py-3 text-[14.5px] text-ink-2">{t("se.table.empty")}</li>}
                  {at.map((g) => (
                    <li key={g.id} className="flex items-center gap-3 py-2.5">
                      <span className="min-w-0 flex-1"><span className="block text-[15px]">{g.name}</span><span className="block text-[12.5px] text-ink-2">{[g.plusOneOf ? t("se.plusOne") : sideOf(g), mealName(g.meal), g.dietary].filter(Boolean).join(" · ")}</span></span>
                      <button onClick={() => unassign(g.id)} className="h-10 rounded-[2px] px-3 text-[13.5px] text-bronze underline underline-offset-4 cursor-pointer">{t("se.takeOff")}</button>
                    </li>
                  ))}
                </ul>
              )}
              <div className="mt-6 flex flex-wrap justify-between gap-3">
                <button onClick={() => removeTable(openTable)} className="inline-flex h-10 items-center gap-1.5 rounded-[2px] px-3 text-[14px] text-no hover:bg-no-dot/10 cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /> {t("se.removeTable")}</button>
                <div className="flex gap-2">
                  <button onClick={() => { setSettings({ ...openTable }); setTableOpen(null); }} className="inline-flex h-11 items-center rounded-[2px] border border-ink/15 px-4 text-[14px] transition hover:border-ink/35 cursor-pointer">{t("se.editTable")}</button>
                  <button onClick={() => setTableOpen(null)} className="inline-flex h-11 items-center rounded-[2px] bg-act px-5 text-[14px] text-on-act transition hover:bg-act-2 cursor-pointer">{t("se.doneBtn")}</button>
                </div>
              </div>
            </div>
          );
        })()}
      </Modal>

      {/* choose who sits in this seat */}
      <Modal open={!!seatPicker} onClose={() => setSeatPicker(null)} label={t("se.picker")}>
        {seatPicker && pickerTable && (() => {
          const occupant = chairs(pickerTable, db.guests)[seatPicker.seat] ?? null;
          const list = assignable.filter((g) => g.table === null || g.table === pickerTable.id);
          return (
            <div className="p-7 sm:p-8">
              <h2 className="font-display text-[28px] leading-none text-ink"><TableName name={t("se.picker.title", { table: pickerTable.name, n: seatPicker.seat + 1 })} /></h2>
              <p className="mt-2 text-[14px] text-ink-2">{occupant ? t("se.picker.sits", { name: occupant.name }) : t("se.picker.nobody")}</p>
              {occupant && (
                <button onClick={() => { unassign(occupant.id); setSeatPicker(null); }} className="mt-3 h-10 rounded-[2px] px-0 text-[14px] text-bronze underline underline-offset-4 cursor-pointer">{t("se.picker.takeOff", { name: firstName(occupant.name) })}</button>
              )}
              <input value={pickerQ} onChange={(e) => setPickerQ(e.target.value)} placeholder={t("se.picker.find")} className={`${inputCls} mt-4`} aria-label={t("se.picker.find.aria")} autoFocus />
              <div className="mt-3 max-h-72 overflow-y-auto">
                {list.slice(0, 50).map((g) => (
                  <button key={g.id} onClick={() => seatHere(g, pickerTable.id, seatPicker.seat)}
                    className="flex w-full items-center gap-3 border-b border-ink/8 px-1 py-2.5 text-left transition hover:bg-ink/[.03] cursor-pointer">
                    <span className="min-w-0 flex-1"><span className="block text-[15px] text-ink">{g.name}</span><span className="block text-[12.5px] text-ink-2">{[sideOf(g), g.household, g.dietary].filter(Boolean).join(" · ")}</span></span>
                    {g.table === pickerTable.id && <span className="text-[12.5px] text-ink-2">{t("se.picker.here")}</span>}
                  </button>
                ))}
                {list.filter((g) => g.table === null).length === 0 && <p className="px-1 py-5 text-[14px] text-ink-2">{t("se.picker.none")}</p>}
              </div>
            </div>
          );
        })()}
      </Modal>

      {/* edit a table */}
      <Modal unsaved={!!settings && JSON.stringify(settings) !== JSON.stringify(db.tables.find((x) => x.id === settings.id))} open={!!settings} onClose={() => setSettings(null)} label={t("se.editTable")}>
        {settings && (
          <div className="p-7 sm:p-8">
            <h2 className="font-display text-[28px] leading-none text-ink"><TableName name={t("se.editing", { name: settings.name })} /></h2>
            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              <Field label={t("se.f.name")}><input className={inputCls} value={settings.name} onChange={(e) => setSettings({ ...settings, name: e.target.value })} /></Field>
              <Field label={t("se.f.shape")}>
                <select className={`${selectCls} w-full`} value={settings.shape} onChange={(e) => setSettings({ ...settings, shape: e.target.value as TableShape })}>
                  {SHAPES.map((s) => <option key={s} value={s}>{t(`se.shape.${s}`)}</option>)}
                </select>
              </Field>
              {settings.shape !== "sweetheart" && (
                <Field label={t("se.f.seats")}>
                  <div className="flex items-center gap-3">
                    <button type="button" aria-label={t("se.fewer")} onClick={() => setSettings({ ...settings, capacity: Math.max(2, settings.capacity - 1) })} className="h-11 w-11 rounded-full border border-ink/15 text-lg text-ink transition hover:border-ink/40 cursor-pointer">−</button>
                    <span className="w-8 text-center text-[20px] tabular-nums text-ink">{settings.capacity}</span>
                    <button type="button" aria-label={t("se.more")} onClick={() => setSettings({ ...settings, capacity: Math.min(16, settings.capacity + 1) })} className="h-11 w-11 rounded-full border border-ink/15 text-lg text-ink transition hover:border-ink/40 cursor-pointer">+</button>
                  </div>
                </Field>
              )}
            </div>
            <div className="mt-7">
              <p className="text-[14px] font-medium text-ink-2">{t("se.linen")}</p>
              <div className="mt-3 grid grid-cols-4 gap-2.5">
                {TABLE_SKINS.map((sk) => {
                  const locked = !!sk.lockedBy && !can(db.plan, "premiumSkins");
                  const active = skinOf(settings) === sk.id;
                  return (
                    <button key={sk.id} type="button" aria-pressed={active} title={locked ? t("se.skinLocked", { skin: t(`se.skin.${sk.id}`), plan: PLANS.luxe.name }) : t(`se.skin.${sk.id}.note`)}
                      onClick={() => (locked ? openUpgrade("premiumSkins") : setSettings({ ...settings, skin: sk.id }))}
                      className={`relative overflow-hidden rounded-[3px] p-1.5 text-left transition ${active ? "ring-2 ring-bronze" : "ring-1 ring-ink/10 hover:ring-ink/30"} cursor-pointer`}>
                      <span className="block h-12 w-full rounded-[2px]" style={{ background: SKIN[sk.id].surface, boxShadow: `inset 0 0 0 1px ${SKIN[sk.id].ring}` }} />
                      <span className="mt-1.5 flex items-center gap-1 px-0.5 text-[12.5px] text-ink-2">{locked && <Lock size={10} className="shrink-0 text-bronze" aria-hidden="true" />}{t(`se.skin.${sk.id}`)}</span>
                      {locked && <span className="sr-only">{t("se.partOf", { plan: PLANS.luxe.name })}</span>}
                    </button>
                  );
                })}
              </div>
              {!can(db.plan, "premiumSkins") && <p className="mt-2.5 text-[13px] text-ink-2">{t("se.luxeSkins", { plan: PLANS.luxe.name })}</p>}
            </div>
            <div className="mt-7 flex justify-between">
              <button onClick={() => removeTable(settings)} className="inline-flex h-10 items-center gap-1.5 rounded-[2px] px-3 text-[14px] text-no hover:bg-no-dot/10 cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /> {t("se.removeTable")}</button>
              <div className="flex gap-3">
                <button onClick={() => setSettings(null)} className="inline-flex h-11 items-center rounded-[2px] px-4 text-[14px] text-bronze underline underline-offset-4 cursor-pointer">{t("pl.cancel")}</button>
                <button
                  onClick={() => {
                    // shrinking a table must not strand guests beyond its last seat
                    const stranded = db.guests.filter((g) => g.table === settings.id && g.seat !== null && g.seat >= settings.capacity).length;
                    setDb((d) => ({
                      ...d,
                      tables: d.tables.map((x) => (x.id === settings.id ? settings : x)),
                      guests: d.guests.map((g) => (g.table === settings.id && g.seat !== null && g.seat >= settings.capacity ? { ...g, table: null, seat: null } : g)),
                    }));
                    toast(t("se.saved"), stranded > 0 ? t(stranded > 1 ? "se.saved.backN" : "se.saved.back1", { n: stranded }) : undefined);
                    setSettings(null);
                  }}
                  className="inline-flex h-11 items-center rounded-[2px] bg-act px-5 text-[14px] text-on-act transition hover:bg-act-2 cursor-pointer"
                >
                  {t("se.save")}
                </button>
              </div>
            </div>
          </div>
        )}
      </Modal>

      {/* edit something in the room. It used to sit inside the table modal, so it never opened */}
      <Modal guard open={!!venueEdit} onClose={() => setVenueEdit(null)} label={t("se.object")}>
        {venueEdit && (
          <div className="p-7 sm:p-8">
            <h2 className="font-display text-[28px] leading-none text-ink">{venueEdit.label || t(`se.obj.${venueEdit.kind}`)}</h2>
            <p className="mt-2 text-[14px] text-ink-2">{t(`se.obj.${venueEdit.kind}.hint`)}</p>
            <div className="mt-6"><Field label={t("se.f.name")}><input className={inputCls} placeholder={t(`se.obj.${venueEdit.kind}`)} value={venueEdit.label} onChange={(e) => setVenueEdit({ ...venueEdit, label: e.target.value })} /></Field></div>
            <div className="mt-5 grid grid-cols-2 gap-4">
              <Field label={t("se.f.width")}><input type="range" min={6} max={60} step={1} className="w-full accent-bronze" value={venueEdit.w} onChange={(e) => setVenueEdit({ ...venueEdit, w: Number(e.target.value) })} /></Field>
              <Field label={t("se.f.depth")}><input type="range" min={5} max={50} step={1} className="w-full accent-bronze" value={venueEdit.h} onChange={(e) => setVenueEdit({ ...venueEdit, h: Number(e.target.value) })} /></Field>
            </div>
            <div className="mt-7 flex justify-between">
              <button
                onClick={() => {
                  const before = db.venueObjects;
                  const id = venueEdit.id;
                  setDb((d) => ({ ...d, venueObjects: d.venueObjects.filter((o) => o.id !== id) }));
                  toast(t("se.removed", { name: venueEdit.label || t(`se.obj.${venueEdit.kind}`) }), undefined, "info", {
                    label: t("se.undo"), run: () => setDb((d) => ({ ...d, venueObjects: putBack(d.venueObjects, before, new Set([id])) })),
                  });
                  setVenueEdit(null);
                }}
                className="inline-flex h-10 items-center gap-1.5 rounded-[2px] px-3 text-[14px] text-no hover:bg-no-dot/10 cursor-pointer"
              >
                <Trash2 size={15} strokeWidth={1.6} /> {t("se.remove")}
              </button>
              <div className="flex gap-3">
                <button onClick={() => setVenueEdit(null)} className="inline-flex h-11 items-center rounded-[2px] px-4 text-[14px] text-bronze underline underline-offset-4 cursor-pointer">{t("pl.cancel")}</button>
                <button onClick={() => { setDb((d) => ({ ...d, venueObjects: d.venueObjects.map((o) => (o.id === venueEdit.id ? venueEdit : o)) })); setVenueEdit(null); }} className="inline-flex h-11 items-center rounded-[2px] bg-act px-5 text-[14px] text-on-act transition hover:bg-act-2 cursor-pointer">{t("se.save")}</button>
              </div>
            </div>
          </div>
        )}
      </Modal>

      {/* Hidden on screen; @media print swaps the app out for this. */}
      <SeatingSheet />
    </div>
  );
}
