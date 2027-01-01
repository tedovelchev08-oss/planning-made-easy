import { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion, useMotionValue } from "framer-motion";
import { AlertTriangle, ChevronDown, Lock, Plus, Printer, Search, Trash2, Undo2, X } from "lucide-react";
import { FloorObject, Guest, SeatTable, TableShape, TABLE_SKINS, initials } from "../../lib/data";
import { mealName as nameOfMeal } from "../../lib/menu";
import { useApp } from "../../lib/store";
import { useMediaQuery } from "../../lib/hooks";
import { useT } from "../../lib/i18n";
import { PLANS, can } from "../../lib/plans";
import { playChime } from "../../lib/sound";
import { chairs, companions, familyOf, freeChairs, keptApart, seatGuests, seatingNotes, sitsAt } from "../../lib/seating";
import { putBack } from "../../lib/storeData";
import { newId } from "../../lib/api";
import { M, asSaved, freeSpot, mostAt, newTables, objectIn, roomSize, tableReach, thingForm, touching, type Size } from "../../lib/floor";
import { keptIn, placeOf, resized, sizeOf, type Item } from "../../lib/pulling";
import { floorPicture } from "../../lib/roomArt";
import { LOOKS, type RoomLook } from "../../lib/looks";
import { THINGS } from "../../lib/things";
import { Field, Modal, inputCls, selectCls } from "../ui";
import { FAR, FloorControls, useFloorView } from "./SeatingRoom";
import SeatingSheet from "./SeatingSheet";
import { Handles, turnedBy, useDraft } from "./RoomItem";
import { LookPanel, ThingsPanel, readPiece, type Piece } from "./RoomPanel";
import { RoomBar } from "./RoomBar";
import { RoomTable } from "./RoomTable";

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
import { CoupleRings, SHAPES, SKIN, TableName, VenueNode, firstName, footprint, roomLayout, skinOf, snapPct } from "./SeatingParts";

type View = "room" | "tables" | "board";

/** a real room tried on a plan without it: for this visit only, so nobody finds their plan changed tomorrow */
let trying = false;

/** one thing done in the room, and how everything it touched was before */
interface Step {
  tables: Map<string, SeatTable | null>;
  things: Map<string, FloorObject | null>;
  /** the lists as they stood, for the order */
  all: { tables: SeatTable[]; things: FloorObject[] };
  seats: { id: string; table: string | null; seat: number | null }[];
  room?: { was: RoomLook | undefined };
}

/** what differs between two lists, by id: as it is in the second, or null where it isn't */
function differs<T extends { id: string }>(from: T[], to: T[]): Map<string, T | null> {
  const a = new Map(from.map((x) => [x.id, x])), b = new Map(to.map((x) => [x.id, x]));
  const out = new Map<string, T | null>();
  for (const x of to) { const y = a.get(x.id); if (!y || (y !== x && JSON.stringify(y) !== JSON.stringify(x))) out.set(x.id, x); }
  for (const x of from) if (!b.has(x.id)) out.set(x.id, null);
  return out;
}
/** the list with only those changed, so whatever a partner did meanwhile stays */
function changed<T extends { id: string }>(list: T[], by: Map<string, T | null>): T[] {
  const there = new Set(list.map((x) => x.id));
  return [...list.filter((x) => by.get(x.id) !== null).map((x) => by.get(x.id) ?? x), ...[...by.values()].filter((x): x is T => !!x && !there.has(x.id))];
}
/** guests whose chair a table no longer has move to a free one */
function reseated(guests: Guest[], table: SeatTable): Guest[] {
  const at = chairs(table, guests);
  return guests.map((g) => { const i = g.table === table.id ? at.indexOf(g) : -1; return i >= 0 && i < table.capacity && g.seat !== i ? { ...g, seat: i } : g; });
}

function useIsPhone() {
  const [phone, setPhone] = useState(() => typeof window !== "undefined" && !!window.matchMedia?.("(max-width: 899px), (max-height: 500px) and (pointer: coarse)").matches);
  useEffect(() => {
    const mq = window.matchMedia?.("(max-width: 899px), (max-height: 500px) and (pointer: coarse)");
    if (!mq) return;
    const on = () => setPhone(mq.matches);
    mq.addEventListener?.("change", on);
    return () => mq.removeEventListener?.("change", on);
  }, []);
  return phone;
}

/** a tree or a parasol over a table */
const hangsOver = (o: FloorObject, tables: SeatTable[], floor: Size) => {
  const f = thingForm(o), r = (Math.max(f.w, f.h) / 2) * M;
  return tables.some((x) => { const z = tableReach(x); return Math.hypot(((x.x - o.x) / 100) * floor.w, ((x.y - o.y) / 100) * floor.h) < r + Math.min(z.hw, z.hh) * 0.7; });
};

export default function Seating() {
  const { db, setDb, toast, openUpgrade } = useApp();
  const { t } = useT();
  /** t, for the parts below where t names a table */
  const tr = t;
  const phone = useIsPhone();
  const [view, setView] = useState<View>(() => (typeof window !== "undefined" && window.matchMedia?.("(max-width: 899px)").matches ? "tables" : "room"));
  const canvasRef = useRef<HTMLDivElement>(null);
  /** the room at 100%: it grows with the tables, and is the same on every screen */
  const floor: Size = useMemo(() => roomSize(db.tables, db.venueObjects ?? []), [db.tables, db.venueObjects]);
  /** the room over the full screen */
  const [full, setFull] = useState(false);
  /** a phone on its side: the buttons lie beside the room, which takes the whole height */
  const low = useMediaQuery("(orientation: landscape) and (max-height: 500px)") && phone;
  const win = useFloorView(floor, phone, view === "room", full);
  const fullRef = useRef<HTMLDivElement>(null), before = useRef(() => {});
  const openFull = () => { before.current = win.back(); setChosen(null); setFull(true); win.zoomTo("fit"); };
  const closeFull = () => { setFull(false); before.current(); };
  useEffect(() => {
    if (!full) return;
    const el = fullRef.current, was = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    el?.querySelector<HTMLElement>("[data-close]")?.focus();
    return () => { document.body.style.overflow = was; window.setTimeout(() => document.querySelector<HTMLElement>("[data-full]")?.focus({ preventScroll: true }), 0); };
  }, [full]);
  /** the page behind it can't be reached with Tab */
  const stay = (e: React.KeyboardEvent) => {
    if (!full || e.key !== "Tab") return;
    const all = [...(fullRef.current?.querySelectorAll<HTMLElement>('button:not(:disabled):not([tabindex="-1"]),[tabindex="0"]') ?? [])], edge = e.shiftKey ? all[0] : all[all.length - 1];
    if (edge && e.target === edge) { e.preventDefault(); (e.shiftKey ? all[all.length - 1] : all[0]).focus(); }
  };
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
  const [undo, setUndo] = useState<{ table: SeatTable; n: number; step: Step } | null>(null);
  /** what was done in the room, the last one first to go back */
  const steps = useRef<Step[]>([]);
  const [canUndo, setCanUndo] = useState(false);
  /** the table or thing chosen in the room */
  const [chosen, setChosen] = useState<string | null>(null);
  const byKey = useRef(false);
  const barRef = useRef<HTMLButtonElement>(null);
  const draft = useDraft();
  const cx = useMotionValue(0), cy = useMotionValue(0);
  const carry = useMemo(() => ({ x: cx, y: cy }), [cx, cy]);
  const [tab, setTab] = useState<"guests" | "things" | "room">("guests");
  /** how many sat at a table, and where it stood, before its shape was changed: it comes back with its old shape */
  const wants = useRef(new Map<string, { n: number; x: number; y: number }>());
  const [liveMsg, setLiveMsg] = useState("");
  /** the seat just filled, for its small settling moment */
  const [justSeated, setJustSeated] = useState<string | null>(null);
  useEffect(() => {
    if (!justSeated) return;
    const t = window.setTimeout(() => setJustSeated(null), 1200);
    return () => window.clearTimeout(t);
  }, [justSeated]);
  const { partnerA, partnerB } = db.wedding;
  const objects = useMemo(() => db.venueObjects ?? [], [db.venueObjects]);
  const luxe = can(db.plan, "premiumSkins");
  const [tried, setTried] = useState(trying);
  /** the room it is drawn as; nothing is the plain plan */
  const look = luxe || tried ? db.wedding.room : undefined;
  const letters = `${initials(partnerA).slice(0, 1)}${initials(partnerB).slice(0, 1)}`;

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

  /** Everything done in the room goes through here, so that everything can be undone. */
  const apply = (next: { tables?: SeatTable[]; things?: FloorObject[]; room?: { to: RoomLook | undefined } }): Step | null => {
    const tables = differs(db.tables, next.tables ?? db.tables), things = differs(objects, next.things ?? objects);
    if (!tables.size && !things.size && !next.room) return null;
    const step: Step = {
      tables: new Map([...tables.keys()].map((id) => [id, db.tables.find((x) => x.id === id) ?? null])),
      things: new Map([...things.keys()].map((id) => [id, objects.find((x) => x.id === id) ?? null])),
      all: { tables: db.tables, things: objects },
      seats: db.guests.filter((g) => g.table && tables.has(g.table)).map((g) => ({ id: g.id, table: g.table, seat: g.seat })),
      ...(next.room ? { room: { was: db.wedding.room } } : {}),
    };
    const smaller = [...tables.values()].filter((x): x is SeatTable => !!x && (db.tables.find((y) => y.id === x.id)?.capacity ?? 0) > x.capacity);
    setDb((d) => ({
      ...d,
      ...(next.room ? { wedding: { ...d.wedding, room: next.room.to } } : {}),
      tables: changed(d.tables, tables),
      venueObjects: changed(d.venueObjects ?? [], things),
      guests: smaller.reduce(reseated, d.guests.map((g) => (g.table && tables.get(g.table) === null ? { ...g, table: null, seat: null } : g))),
    }));
    steps.current = [...steps.current.slice(-39), step];
    setCanUndo(true);
    return step;
  };
  const stepBack = (step: Step | undefined) => {
    if (!step) return;
    const seats = new Map(step.seats.map((x) => [x.id, x]));
    setDb((d) => {
      const tables = putBack(changed(d.tables, new Map([...step.tables].filter(([id, x]) => !x || d.tables.some((y) => y.id === id)))), step.all.tables, new Set(step.tables.keys()));
      return {
        ...d,
        ...(step.room ? { wedding: { ...d.wedding, room: step.room.was } } : {}),
        tables,
        venueObjects: putBack(changed(d.venueObjects ?? [], new Map([...step.things].filter(([id, x]) => !x || (d.venueObjects ?? []).some((y) => y.id === id)))), step.all.things, new Set(step.things.keys())),
        guests: d.guests.map((g) => {
          const was = seats.get(g.id);
          // whoever was seated somewhere else since stays there
          if (was && (!g.table || g.table === was.table)) return { ...g, table: was.table, seat: was.seat };
          return g.table && step.tables.get(g.table) === null ? { ...g, table: null, seat: null } : g;
        }),
      };
    });
    steps.current = steps.current.filter((x) => x !== step);
    setCanUndo(steps.current.length > 0);
    setUndo((u) => (u?.step === step ? null : u));
  };

  const nameFor = (shape: TableShape) => (n: number) => (shape === "head" ? t("se.new.head") : shape === "sweetheart" ? t("se.new.sweetheart") : t("se.new.table", { n }));
  const freeFor = (o: FloorObject) => { const room = roomSize(db.tables, [...objects, o]), z = objectIn(o, room); return freeSpot({ w: (z.w / 100) * room.w, h: (z.h / 100) * room.h }, drawnTables, objects, room); };

  /** something new in the room: where it was dropped, or in a clear place */
  const addPiece = (p: Piece, at?: { x: number; y: number }) => {
    let id: string, name: string, place: { x: number; y: number };
    if ("shape" in p) {
      // the name is the couple's from here on: written in their language, then theirs to change
      const [made] = newTables(1, p.shape, drawnTables, objects, nameFor(p.shape));
      const tb = { ...made, id: newId(), ...(at ?? {}) };
      apply({ tables: at ? arrange([...drawnTables, tb], tb.id) : [...db.tables, tb] });
      ({ id, name } = tb); place = tb;
    } else {
      const k = THINGS[p.kind], bare: FloorObject = { id: newId(), kind: p.kind, label: "", x: 50, y: 50, ...asSaved(k.w, k.h) };
      const o = at ? keptIn({ thing: { ...bare, ...at } }, look, floor).thing : { ...bare, ...freeFor(bare) };
      apply({ things: [...objects, o] });
      id = o.id; name = t(`se.obj.${p.kind}`); place = o;
    }
    setAddOpen(false);
    if (view === "tables" && !("shape" in p)) setView("room");
    if (!at) lookAt(place.x, place.y);
    if (view === "room") { setChosen(id); setLiveMsg(t("se.added", { name })); }
    else toast(t("se.added", { name }));
  };

  /** as many round tables as the guests without a chair need */
  const addMissing = () => {
    const more = newTables(missing, "round", drawnTables, objects, nameFor("round")).map((x) => ({ ...x, id: newId() }));
    const step = apply({ tables: [...db.tables, ...more] });
    toast(more.length === 1 ? t("se.added", { name: more[0].name }) : t("se.added.n", { n: more.length }), undefined, "success", step ? { label: t("se.undo"), run: () => stepBack(step) } : undefined);
  };

  const removeTable = (tb: SeatTable) => {
    const step = apply({ tables: db.tables.filter((x) => x.id !== tb.id) });
    if (step) setUndo({ table: tb, n: step.seats.length, step });
    setSettings(null);
    setTableOpen(null);
    setChosen(null);
  };
  const restoreTable = () => {
    if (!undo) return;
    stepBack(undo.step);
    toast(t("se.isBack", { name: undo.table.name }));
  };
  const removeThing = (o: FloorObject) => {
    const step = apply({ things: objects.filter((x) => x.id !== o.id) });
    setChosen(null);
    if (step) toast(t("se.removed", { name: o.label || t(`se.obj.${o.kind}`) }), undefined, "info", { label: t("se.undo"), run: () => stepBack(step) });
  };

  // the floor has room for its tables; only a corner crammed by hand draws them a little smaller
  const baseScale = 1, minScale = 0.8;
  const layout = useMemo(() => roomLayout((sc) => db.tables.map((x) => footprint(x, sc)), floor, baseScale, minScale), [db.tables, floor]);
  const scale = layout.scale * zoom;
  const placed = layout.at;
  /** the tables where they are drawn, which is where a new one must fit in */
  const drawnTables = useMemo(() => db.tables.map((x) => ({ ...x, ...(placed.get(x.id) ?? {}) })), [db.tables, placed]);
  /** the whole of a big room at once: a map of table names, its chairs dots */
  const far = zoom < FAR;
  const bad = useMemo(() => touching(drawnTables, objects, floor), [drawnTables, objects, floor]);

  /**
   * A table stays where it's put down. The room is drawn with its tables
   * nudged apart, so what is saved is the room as it then looks, every table
   * that made way included: otherwise the next move starts from places nobody
   * has seen, and the whole room shifts.
   */
  function arrange(list: SeatTable[], held: string): SeatTable[] {
    const { at } = roomLayout((sc) => list.map((x) => footprint(x, sc)), roomSize(list, objects), baseScale, minScale, held);
    return list.map((x) => {
      const p = at.get(x.id), was = db.tables.find((y) => y.id === x.id);
      if (!p) return x;
      // not a hair's breadth: that isn't a move
      if (was && Math.abs(p.x - was.x) < 0.05 && Math.abs(p.y - was.y) < 0.05) return { ...x, x: was.x, y: was.y };
      return { ...x, x: snapPct(p.x), y: snapPct(p.y) };
    });
  }
  /** in line with a neighbour when it is nearly so already */
  const inLine = (id: string, x: number, y: number) => {
    const near = (v: number, key: "x" | "y", of: number) => {
      const all = [...drawnTables, ...objects].filter((o) => o.id !== id).map((o) => o[key]).sort((a, b) => Math.abs(a - v) - Math.abs(b - v));
      return all.length && (Math.abs(all[0] - v) / 100) * of < 7 ? all[0] : v;
    };
    return { x: near(x, "x", floor.w), y: near(y, "y", floor.h) };
  };
  const moveThing = (id: string) => (x: number, y: number, exact?: boolean) => {
    if (win.pinching.current) return;
    apply({ things: objects.map((o) => (o.id === id ? { ...o, ...(exact ? { x, y } : inLine(id, x, y)) } : o)) });
  };
  const moveTable = (id: string) => (x: number, y: number, exact?: boolean) => {
    if (win.pinching.current) return; // two fingers on a table zoom, they don't carry it off
    wants.current.delete(id);
    apply({ tables: arrange(drawnTables.map((x2) => (x2.id === id ? { ...x2, ...(exact ? { x, y } : inLine(id, x, y)) } : x2)), id) });
  };

  const itemOf = (id: string | null): Item | null => {
    const tb = drawnTables.find((x) => x.id === id), o = objects.find((x) => x.id === id);
    return tb ? { table: tb } : o ? { thing: o } : null;
  };
  const chosenItem = itemOf(chosen);
  const sitting = (id: string) => (drawnTables.find((x) => x.id === id)?.shape === "sweetheart" ? 0 : guestsAt(id).length);
  /** pulled, turned or given another shape */
  const change = (next: Item) => {
    if (next.table) apply({ tables: arrange(drawnTables.map((x) => (x.id === next.table.id ? next.table : x)), next.table.id) });
    else apply({ things: objects.map((o) => (o.id === next.thing.id ? next.thing : o)) });
  };
  const pulledTo = (next: Item) => { wants.current.delete(placeOf(next).id); change(next); };
  const keyed = (id: string) => (key: "+" | "-" | "r") => {
    const it = itemOf(id);
    if (!it) return;
    const next = key === "r" ? keptIn(turnedBy(it, 15), look, floor) : resized(it, key === "+" ? 1 : -1, { room: look, floor, seated: sitting(id) });
    pulledTo(next);
    const z = sizeOf(next, look);
    setLiveMsg(key === "r" ? `${placeOf(next).angle ?? 0}°` : t(`se.size.${z.unit}`, { n: z.n, m: z.m ?? "" }));
  };
  const reshape = (tb: SeatTable, shape: TableShape) => {
    if (tb.shape === shape) return;
    const most = mostAt(shape), n = sitting(tb.id);
    if (n > most) { toast(t("se.shape.few", { shape: t(`se.shape.${shape}`), n: most }), t("se.shape.few.body", { table: tb.name, n }), "warn"); return; }
    const want = wants.current.get(tb.id) ?? { n: tb.capacity, x: tb.x, y: tb.y };
    wants.current.set(tb.id, want);
    change(keptIn({ table: { ...tb, x: want.x, y: want.y, shape, capacity: Math.min(most, want.n) } }, look, floor));
  };
  /** the next of the three rooms, for this one table or dance floor */
  const relook = (it: Item) => {
    if (!look) return;
    const usual = it.table ? look.table : look.dance, next = LOOKS[(LOOKS.indexOf(placeOf(it).look ?? usual) + 1) % LOOKS.length], l = next === usual ? undefined : next;
    change(it.table ? { table: { ...it.table, look: l } } : { thing: { ...it.thing, look: l } });
  };
  const copy = (it: Item) => {
    const id = newId();
    if (it.table) {
      const [made] = newTables(1, it.table.shape, drawnTables, objects, nameFor(it.table.shape));
      const tb: SeatTable = { ...it.table, id, name: made.name }, room = roomSize([...db.tables, tb], objects), z = tableReach(tb);
      const o = { ...tb, ...freeSpot({ w: z.hw * 2, h: z.hh * 2 }, drawnTables, objects, room, tb.shape === "round") };
      apply({ tables: [...db.tables, o] });
      lookAt(o.x, o.y);
    } else {
      const o = { ...it.thing, id, ...freeFor(it.thing) };
      apply({ things: [...objects, o] });
      lookAt(o.x, o.y);
    }
    setChosen(id);
  };
  const choose = (id: string, key: boolean) => { byKey.current = key; setChosen(id); if (key && chosen === id) barRef.current?.focus(); };
  useEffect(() => { if (chosen && byKey.current) { byKey.current = false; barRef.current?.focus(); } }, [chosen]);
  useEffect(() => { if (view !== "room") { setChosen(null); setFull(false); } }, [view]);
  const chooseRoom = (r: RoomLook | undefined) => {
    if (r && !luxe) { trying = true; setTried(true); }
    if (JSON.stringify(r) !== JSON.stringify(db.wedding.room)) apply({ room: { to: r } });
  };
  const modal = !!tableOpen || !!settings || !!venueEdit || !!seatPicker;
  useEffect(() => {
    if (view !== "room" || modal) return;
    const key = (e: KeyboardEvent) => {
      if (/^(INPUT|TEXTAREA|SELECT)$/.test((e.target as HTMLElement).tagName)) return;
      if (e.key === "Escape" && chosen) {
        // back to what it was, if the bar had the focus
        if (document.activeElement?.closest("[role=toolbar]")) canvasRef.current?.querySelector<HTMLElement>(`[data-table="${chosen}"],[data-thing="${chosen}"]`)?.focus();
        setChosen(null);
      } else if (e.key === "Escape" && full) closeFull();
      else if ((e.ctrlKey || e.metaKey) && !e.shiftKey && e.key.toLowerCase() === "z" && steps.current.length) { e.preventDefault(); stepBack(steps.current[steps.current.length - 1]); }
      else if (e.key === "Delete" && chosenItem) { if (chosenItem.table) removeTable(chosenItem.table); else removeThing(chosenItem.thing); }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });

  // a room wider than the screen opens on its tables, not on an empty corner of the floor
  const framed = useRef(false);
  useEffect(() => {
    if (view !== "room") { framed.current = false; return; }
    if (framed.current || placed.size === 0) return;
    const pts = [...placed.values()];
    lookAt(pts.reduce((a, p) => a + p.x, 0) / pts.length, pts.reduce((a, p) => a + p.y, 0) / pts.length);
    framed.current = true;
  }, [view, placed, lookAt]);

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

  /** the same seat chips, things and rooms: beside the floor on a laptop, under it on a phone */
  const tabs = (
    <div role="tablist" aria-label={t("se.tabs")} className={`flex shrink-0 rounded-full bg-[var(--pl-card)] p-1 ring-1 ring-[var(--pl-line)] ${phone ? "" : "mb-3"}`}>
      {(["guests", "things", "room"] as const).map((v) => (
        <button key={v} type="button" role="tab" aria-selected={tab === v} onClick={() => setTab(v)} className={`h-9 min-w-0 flex-1 truncate rounded-full px-2 text-[13.5px] transition cursor-pointer ${tab === v ? "bg-act text-on-act" : "hover:bg-tint/5"}`}>
          {t(`se.tab.${v}`)}{v === "guests" && toPlace.length > 0 && <span className={`ml-1.5 tabular-nums ${tab === v ? "text-count" : "text-[var(--pl-ink-2)]"}`}>{toPlace.length}</span>}
        </button>
      ))}
    </div>
  );
  const keep = !luxe && db.wedding.room && (
    <div className={`text-[13.5px] leading-snug ${phone ? "px-4 pt-2" : "mb-4 border-b border-[var(--pl-line)] pb-4"}`}>
      <p>{t(look ? "se.room.trying" : "se.room.kept", { plan: PLANS.luxe.name })}</p>
      <p className="flex flex-wrap gap-x-5">
        <button type="button" onClick={() => openUpgrade("premiumSkins")} className="min-h-11 text-bronze underline underline-offset-4 cursor-pointer sm:min-h-8">{t("se.room.keep", { plan: PLANS.luxe.name })}</button>
        {!look && <button type="button" onClick={() => { trying = true; setTried(true); }} className="min-h-11 text-bronze underline underline-offset-4 cursor-pointer sm:min-h-8">{t("se.room.show")}</button>}
      </p>
    </div>
  );
  const bar = chosenItem && (
    <RoomBar
      item={chosenItem} room={look} phone={phone} refit={barRef}
      name={chosenItem.table ? chosenItem.table.name : chosenItem.thing.label || t(`se.obj.${chosenItem.thing.kind}`)}
      onShape={(s) => chosenItem.table && reshape(chosenItem.table, s)}
      onOpen={() => (chosenItem.table ? setTableOpen(chosenItem.table.id) : setVenueEdit({ ...chosenItem.thing }))}
      onLook={() => relook(chosenItem)} onCopy={() => copy(chosenItem)}
      onRemove={() => (chosenItem.table ? removeTable(chosenItem.table) : removeThing(chosenItem.thing))}
      onClose={() => setChosen(null)}
    />
  );
  /** the bar keeps out of the way of what is chosen */
  const barOnTop = !!chosenItem && (placeOf(chosenItem).y / 100) * floor.h * zoom - (win.frameRef.current?.scrollTop ?? 0) > (win.frameRef.current?.clientHeight ?? 600) * 0.6;
  const downAt = useRef({ x: 0, y: 0 });

  const legend = (
    <p className="flex flex-wrap gap-x-5 gap-y-1 text-[12.5px] text-[var(--pl-ink-2)]">
      <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-seat" aria-hidden="true" /> {t("se.legend.seated")}</span>
      {!look && <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full ring-[1.4px] ring-bronze/60" aria-hidden="true" /> {t("se.legend.empty")}</span>}
      <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full bg-seat ring-2 ring-plus-one" aria-hidden="true" /> {t("se.plusOne")}</span>
      {bad.size > 0 && <span className="flex items-center gap-1.5"><span className="h-3 w-3 rounded-full ring-2 ring-no-dot" aria-hidden="true" /> {t("se.legend.touch")}</span>}
    </p>
  );

  const room = (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 lg:h-[calc(100dvh-210px)] lg:min-h-[420px] lg:grid-cols-[290px_minmax(0,1fr)]">
      <div className="hidden min-h-0 flex-col lg:flex">
        {tabs}
        {tab === "guests" ? <div className="flex min-h-0 flex-1 [&>section]:w-full">{toPlaceList}</div> : (
          <section className="pl-card flex min-h-0 flex-1 flex-col" aria-label={t(`se.tab.${tab}`)}>
            {tab === "things" ? <ThingsPanel room={look} phone={false} onAdd={(p) => addPiece(p)} /> : <LookPanel room={look} phone={false} note={keep} onRoom={chooseRoom} />}
          </section>
        )}
      </div>
      <div ref={fullRef} onKeyDown={stay} {...(full ? { role: "dialog", "aria-modal": true, "aria-label": t("se.zoom.fit") } : {})}
        className={full ? "fixed inset-0 z-[60] flex flex-col bg-floor-edge pt-[env(safe-area-inset-top)]" : "flex min-h-0 min-w-0 flex-col gap-3"}>
        {/* above the room, so the whole-room button is never below the edge of the screen */}
        {(!phone || full) && (
          <div className={`flex items-center justify-between gap-2 sm:gap-5 ${full ? "shrink-0 bg-[var(--pl-card)] px-3 py-2 text-[var(--pl-ink)] sm:px-5" : ""} ${full && low ? "pointer-events-none absolute inset-x-0 z-50 !bg-transparent [&_:is(button,[role=group])]:pointer-events-auto" : ""}`}>
            {!phone && legend}
            <div className={`flex items-center gap-2 ${full && phone ? "flex-1 [&>:last-child]:ml-auto" : "shrink-0"} ${low ? "[&>:last-child]:!ml-0" : ""}`}>
              {full && phone && <FloorControls view={win} floating={false} short={low} />}
              <button type="button" disabled={!canUndo} onClick={() => stepBack(steps.current[steps.current.length - 1])} className={`flex h-11 items-center gap-2 rounded-full bg-[var(--pl-card)] px-4 text-[13.5px] text-[var(--pl-ink)] ring-1 ring-[var(--pl-line)] transition enabled:hover:bg-tint/6 enabled:cursor-pointer disabled:opacity-40 ${full && low ? "ml-auto" : ""}`}><Undo2 size={15} strokeWidth={1.6} aria-hidden="true" /> <span className={full && phone ? "sr-only" : ""}>{t("se.undo")}</span></button>
              {!(full && phone) && <FloorControls view={win} floating={false} onFull={full ? undefined : openFull} />}
              {full && <button type="button" data-close="" onClick={closeFull} className="flex h-11 items-center gap-2 rounded-full bg-act px-4 text-[13.5px] text-on-act transition hover:bg-act-2 cursor-pointer"><X size={16} strokeWidth={1.7} aria-hidden="true" /> {t("se.close")}</button>}
            </div>
          </div>
        )}
        <div className={`relative min-h-0 overflow-hidden ${full ? "" : "pl-card"} ${phone && !full ? "h-[calc(100svh-448px)] min-h-[260px] flex-none" : "flex-1"}`}>
        <div ref={win.frameRef} data-floor="" onPointerDown={(e) => { downAt.current = { x: e.clientX, y: e.clientY }; win.onPointerDown(e); }}
          onClick={(e) => { if ((e.target as HTMLElement).hasAttribute("data-floor") && Math.hypot(e.clientX - downAt.current.x, e.clientY - downAt.current.y) < 5) setChosen(null); }}
          tabIndex={win.larger ? 0 : -1} role="region" aria-label={t("se.room")}
          className={`no-scrollbar flex h-full w-full overflow-auto overscroll-contain bg-floor-edge ${win.larger ? "cursor-grab active:cursor-grabbing" : ""}`}>
          <div
            ref={canvasRef}
            data-floor=""
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => {
              const p = readPiece(e.dataTransfer), c = canvasRef.current?.getBoundingClientRect();
              if (!p || !c) return;
              e.preventDefault();
              addPiece(p, { x: snapPct(((e.clientX - c.left) / c.width) * 100), y: snapPct(((e.clientY - c.top) / c.height) * 100) });
            }}
            className={`relative shrink-0 ${look ? "tf-keep text-[var(--pl-ink)]" : ""} ${win.top ? "mx-auto mb-auto" : "m-auto"}`}
            style={{ width: floor.w * zoom, height: floor.h * zoom, ...(look ? { backgroundColor: `var(--floor-${look.floor})`, backgroundImage: `url(${floorPicture(look.floor)})`, backgroundSize: "100% 100%" } : { backgroundColor: "transparent", backgroundImage: "radial-gradient(rgb(122 92 40 / .12) 1px, transparent 1.2px), var(--floor)", backgroundSize: "22px 22px, auto" }) }}
          >
            <p className="sr-only" role="status" aria-live="polite">{liveMsg}</p>
            {objects.map((o) => (
              <VenueNode key={o.id} obj={o} zoom={zoom} room={look} letters={letters} draft={draft} faint={THINGS[o.kind].z === 3 && hangsOver(o, drawnTables, floor)}
                pinching={win.pinching} canvasRef={canvasRef} carry={carry} onGrab={() => setChosen(o.id)} onMove={moveThing(o.id)} onKey={keyed(o.id)} onOpen={(key) => choose(o.id, key)} announce={setLiveMsg} />
            ))}
            {drawnTables.map((x) => (
              <RoomTable key={x.id} table={x} guests={db.guests} room={look} draft={draft} scale={scale} far={far} phone={phone} picked={pickedGuest} justSeated={justSeated} couple={[partnerA, partnerB]} red={bad.has(x.id)} chosen={chosen === x.id}
                pinching={win.pinching} canvasRef={canvasRef} carry={carry} onGrab={() => setChosen(x.id)} onMove={moveTable(x.id)} onKey={keyed(x.id)} announce={setLiveMsg}
                onTable={(key) => (pickedGuest && !isSweet(x) ? assign(pickedGuest.id, x.id) : choose(x.id, key))} onSeat={(i, g) => onSeat(x, i, g)} onGuestDrop={(id) => assign(id, x.id)} />
            ))}
            {chosenItem && <Handles key={chosen} item={chosenItem} room={look} floor={floor} s={M * (chosenItem.table ? scale : zoom)} seated={chosen ? sitting(chosen) : 0} red={!!chosen && bad.has(chosen)} draft={draft} carry={carry} canvasRef={canvasRef} onDone={pulledTo} />}
          </div>
        </div>
        {full && phone && bar && <div className="absolute inset-x-0 bottom-0 z-40 border-t border-[var(--pl-line)] bg-[var(--pl-card)] pb-[env(safe-area-inset-bottom)] text-[var(--pl-ink)]">{bar}</div>}
        {full && phone && !bar && <p className="pointer-events-none absolute inset-x-6 bottom-[max(1rem,env(safe-area-inset-bottom))] text-center text-[13.5px] text-[var(--pl-ink-2)] landscape:hidden">{t("se.full.turn")}</p>}
        {!phone && bar && <div className={`absolute left-1/2 z-40 -translate-x-1/2 ${barOnTop ? "top-3" : "bottom-3"}`}>{bar}</div>}
        </div>
        {phone && !full && legend}
        {!full && <p className="text-[12.5px] text-[var(--pl-ink-2)]">{phone ? t("se.hint.phone") : t("se.hint.laptop")}{!phone && win.larger && <> {t("se.hint.floor")}</>}</p>}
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
                    {SHAPES.map((s) => <button key={s} onClick={() => addPiece({ shape: s })} className="block w-full px-4 py-2.5 text-left text-[14px] hover:bg-tint/5 cursor-pointer">{t(`se.shape.${s}`)}</button>)}
                    <button onClick={() => { setAddOpen(false); setView("room"); setChosen(null); setTab("things"); }} className="mt-1 block w-full border-t border-[var(--pl-line)] px-4 py-2.5 text-left text-[14px] hover:bg-tint/5 cursor-pointer">{t("se.add.object")}</button>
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
          <span className="flex-1">{t(undo.n === 0 ? "se.undo.removed" : undo.n === 1 ? "se.undo.removed1" : "se.undo.removedN", { table: undo.table.name, n: undo.n })}</span>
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
      {phone && !full && (view === "room" || (view === "tables" && toPlace.length > 0)) && (
        <div className="fixed inset-x-0 bottom-[68px] z-30 border-t border-[var(--pl-line)] bg-[var(--pl-card)] shadow-[0_-12px_30px_-18px_rgb(0_0_0/.45)]" style={{ marginBottom: "env(safe-area-inset-bottom)" }}>
          {/* they stand on the tray, so they are in sight however short the screen */}
          {view === "room" && <FloorControls view={win} floating onFull={openFull} />}
          {view === "room" && canUndo && <button type="button" onClick={() => stepBack(steps.current[steps.current.length - 1])} aria-label={t("se.undo")} className="absolute bottom-full right-3 mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-[var(--pl-card)] text-[var(--pl-ink)] shadow-[0_12px_26px_-14px_rgb(60_40_15/.7)] ring-1 ring-[var(--pl-line)] cursor-pointer"><Undo2 size={17} strokeWidth={1.6} /></button>}
          {view === "room" && bar ? bar : view === "room" && !pickedGuest ? <div className="px-4 pt-2.5">{tabs}</div> : <p className="px-4 pt-2.5 text-[13px] text-[var(--pl-ink-2)]">
            {pickedGuest ? <>{t(view === "room" ? "se.tray.seat" : "se.tray.table", { name: pickedGuest.name })} <button onClick={() => setPicked(null)} className="text-bronze underline underline-offset-4">{t("pl.cancel")}</button></> : t("se.tray.idle", { n: toPlace.length })}
          </p>}
          {view === "room" && bar ? null : view === "room" && !pickedGuest && tab === "things" ? <ThingsPanel room={look} phone onAdd={(p) => addPiece(p)} />
          : view === "room" && !pickedGuest && tab === "room" ? <LookPanel room={look} phone note={keep} onRoom={chooseRoom} />
          : toPlace.length === 0 ? <p className="px-4 py-4 text-[14px] text-[var(--pl-ink-2)]">{t("se.list.allSeated")}</p> : <>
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
          </>}
        </div>
      )}
      {phone && (view === "room" || (view === "tables" && toPlace.length > 0)) && <div className="h-40" aria-hidden="true" />}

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
                <select className={`${selectCls} w-full`} value={settings.shape} onChange={(e) => { const shape = e.target.value as TableShape; setSettings({ ...settings, shape, capacity: shape === "sweetheart" ? 2 : Math.min(mostAt(shape), settings.capacity) }); }}>
                  {SHAPES.map((s) => <option key={s} value={s}>{t(`se.shape.${s}`)}</option>)}
                </select>
              </Field>
              {settings.shape !== "sweetheart" && (
                <Field label={t("se.f.seats")}>
                  <div className="flex items-center gap-3">
                    <button type="button" aria-label={t("se.fewer")} onClick={() => setSettings({ ...settings, capacity: Math.max(2, settings.capacity - 1) })} className="h-11 w-11 rounded-full border border-ink/15 text-lg text-ink transition hover:border-ink/40 cursor-pointer">−</button>
                    <span className="w-8 text-center text-[20px] tabular-nums text-ink">{settings.capacity}</span>
                    <button type="button" aria-label={t("se.more")} onClick={() => setSettings({ ...settings, capacity: Math.max(settings.capacity, Math.min(mostAt(settings.shape), settings.capacity + 1)) })} className="h-11 w-11 rounded-full border border-ink/15 text-lg text-ink transition hover:border-ink/40 cursor-pointer">+</button>
                  </div>
                </Field>
              )}
            </div>
            {!look && <div className="mt-7">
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
            </div>}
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
            <div className="mt-6"><Field label={t("se.f.name")}><input className={inputCls} placeholder={t(`se.obj.${venueEdit.kind}`)} value={venueEdit.label} onChange={(e) => setVenueEdit({ ...venueEdit, label: e.target.value })} /></Field></div>
            {(() => {
              const f = thingForm(venueEdit), z = sizeOf({ thing: venueEdit }, look), text = t(`se.size.${z.unit}`, { n: z.n, m: z.m ?? "" });
              const slide = (key: "w" | "h") => (
                <Field label={`${t(key === "w" ? "se.f.width" : "se.f.depth")} · ${f[key].toFixed(1)} m`}><input type="range" min={venueEdit.kind === "aisle" ? 0.8 : 1} max={16} step={0.1} className="w-full accent-bronze" value={f[key]} onChange={(e) => setVenueEdit({ ...venueEdit, ...asSaved(key === "w" ? Number(e.target.value) : f.w, key === "h" ? Number(e.target.value) : f.h) })} /></Field>
              );
              if (THINGS[venueEdit.kind].way === "flat") return <div className="mt-5 grid grid-cols-2 gap-4">{slide("w")}{slide("h")}</div>;
              const by = (d: 1 | -1) => setVenueEdit({ ...venueEdit, ...(({ w, h }) => ({ w, h }))(resized({ thing: venueEdit }, d, { room: look, floor }).thing!) });
              const step = "h-11 w-11 rounded-full border border-ink/15 text-lg text-ink transition hover:border-ink/40 cursor-pointer";
              return (
                <div className="mt-5"><Field label={t("se.f.size")}>
                  <div className="flex items-center gap-4">
                    <button type="button" aria-label={t("se.smaller")} onClick={() => by(-1)} className={step}>−</button>
                    <span className="min-w-[110px] text-center text-[15px] tabular-nums text-ink" aria-live="polite">{text}</span>
                    <button type="button" aria-label={t("se.bigger")} onClick={() => by(1)} className={step}>+</button>
                  </div>
                </Field></div>
              );
            })()}
            <div className="mt-7 flex justify-between">
              <button
                onClick={() => { removeThing(venueEdit); setVenueEdit(null); }}
                className="inline-flex h-10 items-center gap-1.5 rounded-[2px] px-3 text-[14px] text-no hover:bg-no-dot/10 cursor-pointer"
              >
                <Trash2 size={15} strokeWidth={1.6} /> {t("se.remove")}
              </button>
              <div className="flex gap-3">
                <button onClick={() => setVenueEdit(null)} className="inline-flex h-11 items-center rounded-[2px] px-4 text-[14px] text-bronze underline underline-offset-4 cursor-pointer">{t("pl.cancel")}</button>
                <button onClick={() => { change(keptIn({ thing: venueEdit }, look, floor)); setVenueEdit(null); }} className="inline-flex h-11 items-center rounded-[2px] bg-act px-5 text-[14px] text-on-act transition hover:bg-act-2 cursor-pointer">{t("se.save")}</button>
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
