import React, { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { Copy, Download, Mail, MessageSquare, Pencil, Plus, Search, Trash2, Upload, X } from "lucide-react";
import { Guest, Rsvp } from "../../lib/data";
import { dishes, mealName as nameOfMeal } from "../../lib/menu";
import { menuOf } from "../../../api/_lib/guestDetails";
import { useApp } from "../../lib/store";
import { csvSeparator, parseCsvLine, toCsvRow } from "../../lib/csv";
import { familyOf, freeChairs, keptApart, seatGuests, setApart } from "../../lib/seating";
import { putBack } from "../../lib/storeData";
import { FREE_GUEST_WARN_AT, PLANS, can, formatPrice, guestLimit } from "../../lib/plans";
import { useCurrency } from "../../lib/currency";
import { EmptyState, Field, Modal, btn, inputCls, selectCls } from "../ui";
import { track } from "../../lib/report";
import { useT } from "../../lib/i18n";
import { MenuWindow } from "./MenuWindow";

/** how many guests a phone shows before "Show all" */
const SHORT = 30;
const RSVPS: Rsvp[] = ["confirmed", "pending", "declined"];

const emptyForm = (): Guest => ({
  id: "", name: "", party: "A", rsvp: "pending", meal: null, table: null, seat: null, plusOneOf: null, dietary: null, notes: "",
});

export default function Guests() {
  const { db, setDb, toast, openUpgrade } = useApp();
  const { t } = useT();
  const mealName = (m: string | null) => nameOfMeal(m, t);
  const menu = useMemo(() => dishes(db), [db]);
  const [menuOpen, setMenuOpen] = useState(false);
  const [longList, setLongList] = useState(false);
  /** the families already named, to choose from as you type */
  const families = useMemo(() => [...new Map(db.guests.flatMap((g) => (g.household?.trim() ? [[g.household.trim().toLowerCase(), g.household.trim()] as const] : []))).values()].sort((a, b) => a.localeCompare(b)), [db.guests]);
  const [groupName, setGroupName] = useState("");
  const [currency] = useCurrency();
  // room left on the free plan's guest list (Infinity once paid)
  const limit = guestLimit(db.plan);
  const room = limit - db.guests.length;
  const [q, setQ] = useState("");
  const [filter, setFilter] = useState<"all" | Rsvp>("all");
  const [selected, setSelected] = useState<string[]>([]);
  const [editing, setEditing] = useState<Guest | null>(null);
  const [isNew, setIsNew] = useState(false);
  const [messaging, setMessaging] = useState<Guest | null>(null);
  const [msgBody, setMsgBody] = useState("");
  const [bulkTable, setBulkTable] = useState("");
  const fileRef = useRef<HTMLInputElement>(null);
  /** draft for the host's linked plus-one while the edit modal is open */
  const [plusOneDraft, setPlusOneDraft] = useState<{ name: string; meal: string | null }>({ name: "", meal: null });

  const hostOf = (g: Guest) => (g.plusOneOf ? db.guests.find((x) => x.id === g.plusOneOf) ?? null : null);

  /** filtered rows, with each plus-one tucked directly under its host */
  const rows = useMemo(() => {
    const needle = q.trim().toLowerCase();
    const found = (g: Guest) => !needle || g.name.toLowerCase().includes(needle) || g.notes.toLowerCase().includes(needle) || (g.dietary ?? "").toLowerCase().includes(needle) || familyOf(g, db.guests).toLowerCase().includes(needle);
    const answered = (g: Guest) => filter === "all" || g.rsvp === filter;
    const ids = new Set(db.guests.map((g) => g.id));
    const companion = new Map(db.guests.filter((g) => g.plusOneOf).map((g) => [g.plusOneOf as string, g]));
    const out: Guest[] = [];
    for (const g of db.guests) {
      // plus-ones stand beside their host; one whose host is gone stands alone, never hidden
      if (g.plusOneOf && ids.has(g.plusOneOf)) continue;
      const po = companion.get(g.id);
      // a couple is found by either name, and by either answer
      if (!(found(g) || (po && found(po))) || !(answered(g) || (po && answered(po)))) continue;
      out.push(g);
      if (po) out.push(po);
    }
    return out;
  }, [db.guests, q, filter]);
  /** ticked and on screen: nothing hidden by a search is ever changed or removed */
  const chosen = useMemo(() => rows.filter((r) => selected.includes(r.id)).map((r) => r.id), [rows, selected]);

  /** confirmed headcount per meal — plus-ones count as real plates */
  const mealTally = useMemo(() => {
    const t = new Map<string, number>();
    for (const g of db.guests) {
      if (g.rsvp === "confirmed" && g.meal) t.set(g.meal, (t.get(g.meal) ?? 0) + 1);
    }
    return [...t.entries()].sort((a, b) => b[1] - a[1]);
  }, [db.guests]);

  // receive quick actions from the ⌘K palette and the mobile dock.
  // openEdit closes over db.guests (to load the plus-one draft), so it is a new
  // function every render — calling it through a ref keeps these window
  // listeners subscribed exactly once. Do NOT add openEdit to the deps array:
  // that would tear down and re-add the listeners on every render.
  const openEditRef = useRef<(g: Guest, fresh: boolean) => void>(() => {});
  useEffect(() => {
    const onFocus = (e: Event) => setQ(((e as CustomEvent).detail as string) ?? "");
    const onAdd = () => openEditRef.current(emptyForm(), true);
    window.addEventListener("luma:guest-focus", onFocus);
    window.addEventListener("luma:guest-add", onAdd);
    return () => { window.removeEventListener("luma:guest-focus", onFocus); window.removeEventListener("luma:guest-add", onAdd); };
  }, []);

  const counts = useMemo(() => ({
    all: db.guests.length,
    confirmed: db.guests.filter((g) => g.rsvp === "confirmed").length,
    pending: db.guests.filter((g) => g.rsvp === "pending").length,
    declined: db.guests.filter((g) => g.rsvp === "declined").length,
  }), [db.guests]);

  const updateGuest = (g: Guest) => setDb((d) => ({ ...d, guests: d.guests.map((x) => (x.id === g.id ? g : x)) }));

  /** a host's answer carries their plus-one along: one answer, one party */
  const answer = (ids: string[], rsvp: Rsvp) =>
    setDb((d) => ({
      ...d,
      guests: d.guests.map((x) => (ids.includes(x.id) || (x.plusOneOf && ids.includes(x.plusOneOf)) ? { ...x, rsvp } : x)),
    }));

  /** seat guests, a chair each; says so when a table has too few */
  const seat = (ids: string[], tableId: string | null) => {
    const { guests, left } = seatGuests(db.guests, db.tables, ids, tableId);
    setDb((d) => ({ ...d, guests }));
    if (left) toast(t("gu.noChair", { n: left, table: tableName(tableId) ?? "" }), t("se.full.body"), "warn");
    return left;
  };
  const tableName = (id: string | null) => (id ? db.tables.find((x) => x.id === id)?.name ?? null : null);
  /** the tables to choose from; a full one is listed but can't be picked, and the couple's own isn't offered */
  const tableOptions = (now: string | null) => db.tables.filter((x) => x.shape !== "sweetheart" || x.id === now).map((x) => {
    const full = x.id !== now && freeChairs(x, db.guests).length === 0;
    return <option key={x.id} value={x.id} disabled={full}>{x.name}{full ? ` · ${t("se.isFull")}` : ""}</option>;
  });

  const toggleSelect = (id: string) =>
    setSelected((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));

  const bulkAnswer = (rsvp: Rsvp, message: string) => {
    answer(chosen, rsvp);
    toast(message, t("gu.updatedN", { n: chosen.length }));
    setSelected([]);
  };

  /** create / update / drop the linked plus-one record to match the draft */
  const reconcilePlusOne = (guests: Guest[], hostId: string, host: Guest): Guest[] => {
    const existing = guests.find((x) => x.plusOneOf === hostId);
    const wantName = plusOneDraft.name.trim();
    if (!wantName) return existing ? guests.filter((x) => x.id !== existing.id) : guests;
    if (existing) {
      return guests.map((x) => (x.id === existing.id ? { ...x, name: wantName, meal: plusOneDraft.meal, rsvp: host.rsvp, party: host.party } : x));
    }
    const po: Guest = {
      id: `g-${Date.now()}-po`, name: wantName, party: host.party, rsvp: host.rsvp,
      meal: plusOneDraft.meal, table: null, seat: null, plusOneOf: hostId,
      dietary: null, notes: t("gu.plusOneOf", { name: host.name.split(" ")[0] }),
    };
    // beside their host, if that table still has a chair
    return host.table ? seatGuests([...guests, po], db.tables, [po.id], host.table).guests : [...guests, po];
  };

  const saveEditing = () => {
    if (!editing) return;
    if (!editing.name.trim()) { toast(t("gu.needName"), t("gu.needName.body"), "warn"); return; }
    // new rows this save would create: the guest, and/or a plus-one not yet on the list
    const addsPlusOne = !!plusOneDraft.name.trim() && !db.guests.some((x) => x.plusOneOf === editing.id);
    const needed = (isNew ? 1 : 0) + (addsPlusOne ? 1 : 0);
    if (needed > room) { openUpgrade("unlimitedGuests"); return; } // the form stays open; nothing typed is lost
    if (isNew) {
      const id = `g-${Date.now()}`;
      const host = { ...editing, id };
      setDb((d) => ({ ...d, guests: setApart(reconcilePlusOne(seatGuests([host, ...d.guests], d.tables, [id], host.table).guests, id, host), id, host.apart ?? []) }));
      track("first_guest"); // recorded once per browser
      toast(t("gu.added", { name: editing.name }), plusOneDraft.name.trim() ? t("gu.added.po") : t("gu.added.body"));
    } else {
      setDb((d) => {
        const was = d.guests.find((x) => x.id === editing.id);
        // a plus-one follows the answer; a new table means a new chair, never someone else's
        let guests = d.guests.map((x) => (x.id === editing.id ? editing : x));
        if (was?.table !== editing.table) guests = seatGuests(guests, d.tables, [editing.id], editing.table).guests;
        return { ...d, guests: setApart(editing.plusOneOf ? guests : reconcilePlusOne(guests, editing.id, editing), editing.id, editing.apart ?? []) };
      });
      toast(t("gu.updated"));
    }
    setEditing(null);
  };

  const openEdit = (g: Guest, fresh: boolean) => {
    setIsNew(fresh);
    setEditing({ ...g, apart: keptApart(g, db.guests).map((x) => x.id) });
    const po = fresh ? null : db.guests.find((x) => x.plusOneOf === g.id);
    setPlusOneDraft({ name: po?.name ?? "", meal: po?.meal ?? null });
  };
  // keep the palette/dock listener (subscribed once, above) pointed at the
  // freshest openEdit without re-subscribing — see the comment there.
  useEffect(() => {
    openEditRef.current = openEdit;
  });

  /** removing a host removes their plus-one too; either way it can be undone */
  const remove = (ids: string[]) => {
    const before = db.guests;
    const gone = new Set(before.filter((x) => ids.includes(x.id) || (x.plusOneOf && ids.includes(x.plusOneOf))).map((x) => x.id));
    setDb((d) => ({ ...d, guests: d.guests.filter((x) => !gone.has(x.id)) }));
    setSelected((s) => s.filter((x) => !gone.has(x)));
    toast(
      gone.size === 1 ? t("gu.removed", { name: before.find((x) => gone.has(x.id))?.name ?? t("gu.guest") }) : t("gu.removedMany"),
      gone.size === 1 ? undefined : t("gu.removedMany.body", { n: gone.size }),
      "info",
      { label: t("se.undo"), run: () => setDb((d) => ({ ...d, guests: putBack(d.guests, before, gone) })) },
    );
  };

  const exportCsv = () => {
    const header = "name,party,rsvp,meal,plus_one_of,table,dietary,notes,family";
    const lines = rows.map((g) =>
      toCsvRow([g.name, g.party, g.rsvp, g.meal, hostOf(g)?.name, tableName(g.table), g.dietary, g.notes, g.household]));
    const blob = new Blob(["\ufeff" + [header, ...lines].join("\n")], { type: "text/csv;charset=utf-8" }) // the mark tells Excel the accents are UTF-8;
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url; a.download = "twofold-guests.csv"; a.click();
    URL.revokeObjectURL(url);
    toast(t("gu.csv"), t("gu.csv.body", { n: rows.length }));
  };

  const importCsv = async (file: File) => {
    const text = (await file.text()).replace(/^\ufeff/, "");
    const lines = text.split(/\r?\n/).filter((l) => l.trim());
    const sep = csvSeparator(lines[0] ?? "");
    const start = lines[0]?.toLowerCase().includes("name") ? 1 : 0;
    const added: Guest[] = [];
    // a table is named by its name; one we don't have leaves the guest to be seated
    const tableId = (name: string) => db.tables.find((x) => x.name.trim().toLowerCase() === name.toLowerCase() || x.id === name)?.id ?? null;
    const wants = new Map<string, string[]>();
    for (const line of lines.slice(start)) {
      const [name, party, rsvp, meal, plusOneOf, table, dietary, notes, family] = parseCsvLine(line, sep);
      if (!name) continue;
      const tbl = table ? tableId(table) : null;
      const id = `g-${Date.now()}-${added.length}`;
      if (tbl) wants.set(tbl, [...(wants.get(tbl) ?? []), id]);
      // link plus-ones to an already-imported host by name
      const host = plusOneOf ? added.find((a) => a.name.toLowerCase() === plusOneOf.toLowerCase()) : null;
      added.push({
        id,
        name,
        party: party === "B" ? "B" : party === "S" ? "S" : "A",
        rsvp: (["confirmed", "pending", "declined"] as Rsvp[]).includes(rsvp as Rsvp) ? (rsvp as Rsvp) : "pending",
        meal: meal || null, table: null, seat: null, plusOneOf: host?.id ?? null, dietary: dietary || null, notes: notes || "",
        ...(family?.trim() ? { household: family.trim().slice(0, 80) } : {}),
      });
    }
    if (!added.length) { toast(t("gu.nothing"), t("gu.nothing.body"), "warn"); return; }
    if (added.length > room) {
      // all or nothing: half an import is harder to untangle than none
      toast(
        t("gu.tooBig"),
        t("gu.tooBig.body", { n: added.length, plan: PLANS.essential.name, room: Math.max(0, room) }),
        "warn",
      );
      openUpgrade("unlimitedGuests");
      return;
    }
    setDb((d) => {
      let guests = [...d.guests, ...added];
      for (const [tbl, ids] of wants) guests = seatGuests(guests, d.tables, ids, tbl).guests;
      return { ...d, guests };
    });
    toast(t("gu.imported"), t("gu.imported.body", { n: added.length }));
  };

  // the answer, in the words a couple uses
  const ANSWER: Record<Rsvp, { word: string; dot: string }> = {
    confirmed: { word: t("gu.coming"), dot: "bg-yes-dot" },
    pending: { word: t("gu.waiting"), dot: "bg-[var(--pl-gold)]" },
    declined: { word: t("gu.cantCome"), dot: "bg-no-dot" },
  };
  const side = (g: Guest) => (g.party === "A" ? t("gu.sideOf", { name: db.wedding.partnerA }) : g.party === "B" ? t("gu.sideOf", { name: db.wedding.partnerB }) : t("gu.both"));
  const answerChip = (g: Guest) => (
    // the three answers to choose from: a tap used to step to the next one, so
    // brushing the list while scrolling could turn a yes into a waiting
    <span className="relative inline-flex min-h-11 shrink-0 md:min-h-9 items-center gap-2 whitespace-nowrap rounded-full border border-[var(--pl-line)] px-3 text-[13px] transition hover:border-tint/30 focus-within:ring-2 focus-within:ring-bronze">
      <span className={`h-[7px] w-[7px] rounded-full ${ANSWER[g.rsvp].dot}`} aria-hidden="true" />
      <span aria-hidden="true">{ANSWER[g.rsvp].word}</span>
      <select
        value={g.rsvp} onChange={(e) => answer([g.id], e.target.value as Rsvp)}
        title={g.plusOneOf ? t("gu.follows") : t("gu.tap")}
        aria-label={t("gu.change", { name: g.name, answer: ANSWER[g.rsvp].word })}
        className="absolute inset-0 h-full w-full cursor-pointer rounded-full opacity-0"
      >
        {RSVPS.map((r) => <option key={r} value={r}>{ANSWER[r].word}</option>)}
      </select>
    </span>
  );
  const plSelect = "h-9 w-full max-w-[190px] rounded-[2px] border border-[var(--pl-line)] bg-transparent px-2 text-[13.5px] text-[var(--pl-ink)] outline-none transition hover:border-tint/30 focus-visible:border-bronze cursor-pointer";
  const quiet = "inline-flex h-10 items-center gap-2 rounded-[2px] border border-[var(--pl-line)] bg-[var(--pl-card)] px-3.5 text-[13.5px] transition hover:border-tint/30 cursor-pointer";

  return (
    <div className="space-y-5">
      {/* the page's title, and what you can do here */}
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="font-display text-[40px] leading-none sm:text-[46px]">{t("gu.title")}</h1>
          <p className="mt-2 text-[15px] text-[var(--pl-ink-2)]">
            {t("gu.sub", { all: counts.all, coming: counts.confirmed, pending: counts.pending })}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => (room > 0 ? openEdit(emptyForm(), true) : openUpgrade("unlimitedGuests"))} className="inline-flex h-10 items-center gap-2 rounded-[2px] bg-act px-4 text-[12px] font-medium uppercase tracking-[0.14em] text-on-act transition hover:bg-act-2 cursor-pointer">
            <Plus size={15} strokeWidth={1.8} /> {t("gu.add")}
          </button>
          <button onClick={() => (can(db.plan, "exports") ? exportCsv() : openUpgrade("exports"))} className={quiet} aria-label={t("gu.export.label")}><Download size={15} strokeWidth={1.6} /><span className="hidden sm:inline">{t("gu.export")}</span></button>
          <button onClick={() => fileRef.current?.click()} className={quiet} aria-label={t("gu.import.label")}><Upload size={15} strokeWidth={1.6} /><span className="hidden sm:inline">{t("gu.import")}</span></button>
          <input ref={fileRef} type="file" accept=".csv,text/csv" className="hidden" aria-label={t("gu.import.file")}
            onChange={(e) => { const f = e.target.files?.[0]; if (f) importCsv(f); e.target.value = ""; }} />
        </div>
      </header>

      {/* the free plan's guest limit, mentioned kindly before it's reached */}
      {limit !== Infinity && db.guests.length >= FREE_GUEST_WARN_AT && (
        <div role="status" className="pl-card flex flex-wrap items-center gap-3 px-5 py-4" style={{ boxShadow: `inset 3px 0 0 ${room > 0 ? "#c9a86a" : "var(--color-no-dot)"}` }}>
          <p className="min-w-0 flex-1 text-[14.5px] text-[var(--pl-ink-2)]">
            {room > 0 ? (
              <><span className="text-[var(--pl-ink)]">{t("gu.growing")}</span> {room === 1 ? t("gu.roomOne", { plan: PLANS.essential.name, limit }) : t("gu.room", { plan: PLANS.essential.name, limit, n: room })}</>
            ) : (
              <><span className="text-[var(--pl-ink)]">{t("gu.limit", { plan: PLANS.essential.name })}</span> {t("gu.limit.body")}</>
            )}
          </p>
          <button onClick={() => openUpgrade("unlimitedGuests")} className={room > 0 ? quiet : "inline-flex h-10 items-center rounded-[2px] bg-act px-4 text-[13.5px] text-on-act cursor-pointer"}>
            {room > 0 ? t("gu.about", { plan: PLANS.celebration.name }) : t("gu.upgrade", { plan: PLANS.celebration.name, price: formatPrice(PLANS.celebration.price, currency) })}
          </button>
        </div>
      )}

      {/* find someone, or narrow the list by their answer */}
      <div className="flex flex-wrap items-center gap-3">
        <div className="relative w-full sm:w-72">
          <Search size={16} strokeWidth={1.6} className="absolute left-3 top-1/2 -translate-y-1/2 text-[var(--pl-ink-2)]" />
          <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("gu.search.ph")} aria-label={t("gu.search")}
            className="h-10 w-full rounded-[2px] border border-[var(--pl-line)] bg-[var(--pl-card)] pl-9 pr-3 text-[14px] outline-none placeholder:text-tint/42 focus-visible:border-bronze" />
        </div>
        <div className="no-scrollbar -mx-4 flex gap-1.5 overflow-x-auto px-4 sm:mx-0 sm:px-0" role="tablist" aria-label={t("gu.filter")}>
          {([["all", t("gu.everyone")], ["confirmed", t("gu.coming")], ["pending", t("gu.waiting")], ["declined", t("gu.cantCome")]] as const).map(([k, label]) => (
            <button key={k} role="tab" aria-selected={filter === k} onClick={() => setFilter(k)}
              className={`h-10 shrink-0 whitespace-nowrap rounded-full px-4 text-[13.5px] transition cursor-pointer ${filter === k ? "bg-act text-on-act" : "border border-[var(--pl-line)] bg-[var(--pl-card)] hover:border-tint/30"}`}>
              {label} <span className={`tabular-nums ${filter === k ? "text-count" : "text-[var(--pl-ink-2)]"}`}>{counts[k]}</span>
            </button>
          ))}
        </div>
      </div>

      {/* plates the kitchen needs: confirmed guests, plus-ones included */}
      {db.guests.length > 0 && (
        <p className="text-[13.5px] text-[var(--pl-ink-2)]" aria-label={t("gu.kitchen.label")}>
          {mealTally.length > 0 ? t("gu.kitchen") : menu.length === 0 ? t("gu.menu.none") : null}{" "}
          {mealTally.map(([meal, n], k) => (
            <span key={meal}>{k > 0 && " · "}<span className="text-[var(--pl-ink)]">{mealName(meal)}</span> <span className="tabular-nums">{n}</span></span>
          ))}{" "}
          <button type="button" onClick={() => setMenuOpen(true)} className="inline-flex min-h-8 items-center text-bronze underline underline-offset-4 cursor-pointer">{t(menuOf(db.invitation.designData?.menu).length ? "gu.menu.edit" : "gu.menu.write")}</button>
        </p>
      )}

      {/* bulk bar */}
      <AnimatePresence>
        {chosen.length > 0 && (
          <motion.div
            initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }}
            className="pl-card flex flex-wrap items-center gap-2 px-4 py-3"
          >
            <span className="text-[14px]">{t("gu.selected", { n: chosen.length })}</span>
            <span className="mx-1 h-4 w-px bg-[var(--pl-line)]" />
            <button onClick={() => bulkAnswer("confirmed", t("gu.markedComing"))} className={quiet}>{t("gu.markComing")}</button>
            <button onClick={() => bulkAnswer("pending", t("gu.setWaiting"))} className={quiet}>{t("gu.setWaiting")}</button>
            <select value={bulkTable} onChange={(e) => setBulkTable(e.target.value)} className={`${plSelect} !h-10`} aria-label={t("gu.tableFor")}>
              <option value="">{t("gu.seatAt")}</option>
              {tableOptions(null)}
            </select>
            <button disabled={!bulkTable} onClick={() => { if (!seat(chosen, bulkTable)) toast(t("gu.seated"), t("gu.updatedN", { n: chosen.length })); setSelected([]); setBulkTable(""); }} className={`${quiet} disabled:opacity-40`}>{t("gu.seat")}</button>
            <input value={groupName} onChange={(e) => setGroupName(e.target.value)} list="guest-families" maxLength={80} placeholder={t("gu.family.ph")} aria-label={t("gu.family")}
              className="h-10 w-40 rounded-[2px] border border-[var(--pl-line)] bg-transparent px-3 text-[13.5px] outline-none placeholder:text-tint/50 focus-visible:border-bronze" />
            <button disabled={!groupName.trim()} onClick={() => {
              const household = groupName.trim();
              setDb((d) => ({ ...d, guests: d.guests.map((x) => (chosen.includes(x.id) ? { ...x, household } : x)) }));
              toast(t("gu.grouped", { name: household }), t("gu.updatedN", { n: chosen.length }));
              setSelected([]); setGroupName("");
            }} className={`${quiet} disabled:opacity-40`}>{t("gu.group")}</button>
            <button onClick={() => remove(chosen)} className={`${quiet} text-no`}>{t("gu.remove")}</button>
            <button onClick={() => setSelected([])} aria-label={t("gu.clear")} className="ml-auto rounded-full p-2 text-[var(--pl-ink-2)] hover:text-[var(--pl-ink)] cursor-pointer"><X size={16} /></button>
          </motion.div>
        )}
      </AnimatePresence>

      {db.guests.length === 0 ? (
        <EmptyState
          title={t("gu.empty")}
          body={t("gu.empty.body")}
          action={<button onClick={() => openEdit(emptyForm(), true)} className={btn.ink}><Plus size={15} /> {t("gu.addFirst")}</button>}
        />
      ) : rows.length === 0 ? (
        <EmptyState title={t("gu.noMatch")} body={t("gu.noMatch.body")} />
      ) : (
        <>
        {/* phone: one line per guest. Tap the name to edit, the answer to change it */}
        <ul className="pl-card overflow-hidden md:hidden" aria-label={t("gu.list")}>
          {(longList ? rows : rows.slice(0, SHORT)).map((g) => {
            const isPlusOne = !!g.plusOneOf;
            const host = hostOf(g);
            const table = g.rsvp === "declined" ? null : tableName(g.table);
            return (
              <li key={g.id} className={`pl-row flex items-center gap-3 px-4 py-3 ${isPlusOne ? "pl-9" : ""}`}>
                <button onClick={() => openEdit(g, false)} className="min-w-0 flex-1 py-1 text-left cursor-pointer" aria-label={t("gu.edit", { name: g.name })}>
                  <span className="block truncate text-[15.5px]">{g.name}</span>
                  <span className="block truncate text-[12.5px] text-[var(--pl-ink-2)]">
                    {[isPlusOne ? t("gu.with", { name: host?.name.split(" ")[0] ?? t("gu.aGuest") }) : null, mealName(g.meal) || null, table ?? (g.rsvp === "confirmed" ? t("gu.notSeated") : null), g.dietary, g.household].filter(Boolean).join(" · ") || side(g)}
                  </span>
                </button>
                {answerChip(g)}
              </li>
            );
          })}
          {rows.length > SHORT && (
            <li className="border-t border-[var(--pl-line)]">
              <button onClick={() => setLongList(!longList)} className="min-h-[52px] w-full text-[14.5px] text-bronze underline underline-offset-4 cursor-pointer">{longList ? t("gu.fewer") : t("gu.allOf", { n: rows.length })}</button>
            </li>
          )}
        </ul>

        <div className="pl-card hidden overflow-x-auto md:block">
          <table className="w-full min-w-[860px] text-left text-[14.5px]">
            <thead>
              <tr className="border-b border-[var(--pl-line)] text-[12.5px] text-[var(--pl-ink-2)]">
                <th className="w-12 px-5 py-3.5 font-normal">
                  <input type="checkbox" aria-label={t("gu.selectAll")} className="h-4 w-4 accent-act"
                    checked={chosen.length > 0 && rows.every((r) => selected.includes(r.id))}
                    onChange={(e) => setSelected(e.target.checked ? rows.map((r) => r.id) : [])} />
                </th>
                <th className="px-3 py-3.5 font-normal">{t("gu.col.guest")}</th>
                <th className="px-3 py-3.5 font-normal">{t("gu.col.answer")}</th>
                <th className="px-3 py-3.5 font-normal">{t("gu.col.meal")}</th>
                <th className="px-3 py-3.5 font-normal">{t("gu.col.table")}</th>
                <th className="px-3 py-3.5 font-normal">{t("gu.col.notes")}</th>
                <th className="px-3 py-3.5"><span className="sr-only">{t("gu.col.actions")}</span></th>
              </tr>
            </thead>
            <tbody>
              {rows.map((g) => {
                const isPlusOne = !!g.plusOneOf;
                const host = hostOf(g);
                return (
                  <tr key={g.id} className={`group border-b border-[var(--pl-line)] last:border-0 transition-colors ${selected.includes(g.id) ? "bg-[rgb(201_168_106/.12)]" : "hover:bg-tint/[2.5%]"}`}>
                    <td className="px-5 py-3">
                      <input type="checkbox" aria-label={t("gu.select", { name: g.name })} className="h-4 w-4 accent-act" checked={selected.includes(g.id)} onChange={() => toggleSelect(g.id)} />
                    </td>
                    <td className={`px-3 py-3 ${isPlusOne ? "pl-8" : ""}`}>
                      <span className="block">{g.name}</span>
                      <span className="block text-[12.5px] text-[var(--pl-ink-2)]">
                        {[isPlusOne ? t("gu.plusOneOf", { name: host?.name.split(" ")[0] ?? t("gu.aGuest") }) : side(g), g.household, g.dietary].filter(Boolean).join(" · ")}
                      </span>
                    </td>
                    <td className="px-3 py-3">{answerChip(g)}</td>
                    <td className="px-3 py-3">
                      <select value={g.meal ?? ""} onChange={(e) => updateGuest({ ...g, meal: e.target.value || null })} className={plSelect} aria-label={t("gu.mealFor", { name: g.name })}>
                        <option value="">{t("gu.notChosen")}</option>
                        {menu.map((m) => <option key={m} value={m}>{mealName(m)}</option>)}
                      </select>
                    </td>
                    <td className="px-3 py-3">
                      <select value={g.table ?? ""} onChange={(e) => seat([g.id], e.target.value || null)} className={plSelect} aria-label={t("gu.tableOf", { name: g.name })}>
                        <option value="">{t("gu.notSeatedCap")}</option>
                        {tableOptions(g.table)}
                      </select>
                    </td>
                    <td className="max-w-[200px] truncate px-3 py-3 text-[13.5px] text-[var(--pl-ink-2)]">{g.notes || "—"}</td>
                    <td className="px-3 py-3">
                      <div className="flex justify-end gap-0.5 opacity-0 transition-opacity group-hover:opacity-100 focus-within:opacity-100">
                        <button onClick={() => { setMessaging(g); setMsgBody(""); }} aria-label={t("gu.message", { name: g.name })} className="rounded-full p-2 text-[var(--pl-ink-2)] transition hover:bg-tint/6 hover:text-[var(--pl-ink)] cursor-pointer"><MessageSquare size={15} strokeWidth={1.6} /></button>
                        <button onClick={() => openEdit(g, false)} aria-label={t("gu.edit", { name: g.name })} className="rounded-full p-2 text-[var(--pl-ink-2)] transition hover:bg-tint/6 hover:text-[var(--pl-ink)] cursor-pointer"><Pencil size={15} strokeWidth={1.6} /></button>
                        <button onClick={() => remove([g.id])} aria-label={t("gu.removeX", { name: g.name })} className="rounded-full p-2 text-[var(--pl-ink-2)] transition hover:bg-no-dot/12 hover:text-no cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /></button>
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        </>
      )}

      <p className={`text-[13px] text-[var(--pl-ink-2)] ${rows.length > SHORT ? "max-md:hidden" : ""}`}>{t("gu.showing", { shown: rows.length, n: db.guests.length })}</p>

      <datalist id="guest-families">{families.map((f) => <option key={f} value={f} />)}</datalist>
      <MenuWindow open={menuOpen} onClose={() => setMenuOpen(false)} />

      {/* add / edit modal */}
      <Modal guard open={!!editing} onClose={() => setEditing(null)} onEnter={saveEditing} label={isNew ? t("gu.addBtn") : t("gu.editModal")}>
        {editing && (
          <div className="p-7 sm:p-8">
            <h2 className="font-display text-2xl text-ink">{isNew ? t("gu.addTitle") : t("gu.edit", { name: editing.name })}</h2>
            <div className="mt-6 grid gap-4 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <Field label={t("gu.fullName")}><input className={inputCls} value={editing.name} onChange={(e) => setEditing({ ...editing, name: e.target.value })} placeholder="Ava Andersson" autoFocus /></Field>
              </div>
              <Field label={t("gu.side")}>
                <select className={`${selectCls} w-full`} value={editing.party} onChange={(e) => setEditing({ ...editing, party: e.target.value as Guest["party"] })}>
                  <option value="A">{t("gu.sideOf", { name: db.wedding.partnerA })}</option>
                  <option value="B">{t("gu.sideOf", { name: db.wedding.partnerB })}</option>
                  <option value="S">{t("gu.shared")}</option>
                </select>
              </Field>
              <Field label={t("gu.answer")}>
                <select className={`${selectCls} w-full`} value={editing.rsvp} onChange={(e) => setEditing({ ...editing, rsvp: e.target.value as Rsvp })}>
                  {RSVPS.map((r) => <option key={r} value={r}>{ANSWER[r].word}</option>)}
                </select>
              </Field>
              <Field label={t("gu.meal")}>
                <select className={`${selectCls} w-full`} value={editing.meal ?? ""} onChange={(e) => setEditing({ ...editing, meal: e.target.value || null })}>
                  <option value="">{t("gu.notChosen")}</option>
                  {menu.map((m) => <option key={m} value={m}>{mealName(m)}</option>)}
                </select>
              </Field>
              <Field label={t("gu.table")}>
                <select className={`${selectCls} w-full`} value={editing.table ?? ""} onChange={(e) => setEditing({ ...editing, table: e.target.value || null })}>
                  <option value="">{t("gu.notSeatedCap")}</option>
                  {tableOptions(isNew ? null : db.guests.find((x) => x.id === editing.id)?.table ?? null)}
                </select>
              </Field>
              <Field label={t("gu.dietary")}><input className={inputCls} value={editing.dietary ?? ""} onChange={(e) => setEditing({ ...editing, dietary: e.target.value || null })} placeholder={t("gu.dietary.ph")} /></Field>
              <Field label={t("gu.family")}><input className={inputCls} list="guest-families" maxLength={80} value={editing.household ?? ""} onChange={(e) => setEditing({ ...editing, household: e.target.value || null })} placeholder={t("gu.family.ph")} /></Field>
              <div className="sm:col-span-2">
                <Field label={t("gu.apart")}>
                  <select className={`${selectCls} w-full`} value="" onChange={(e) => e.target.value && setEditing({ ...editing, apart: [...(editing.apart ?? []), e.target.value] })}>
                    <option value="">{t("gu.apart.add")}</option>
                    {db.guests.filter((x) => x.id !== editing.id && !editing.apart?.includes(x.id)).sort((a, b) => a.name.localeCompare(b.name)).map((x) => <option key={x.id} value={x.id}>{x.name}</option>)}
                  </select>
                </Field>
                {!!editing.apart?.length && (
                  <ul className="mt-2 flex flex-wrap gap-2">
                    {editing.apart.map((id) => {
                      const name = db.guests.find((x) => x.id === id)?.name;
                      return name && (
                        <li key={id} className="inline-flex items-center rounded-full border border-[var(--pl-line)] pl-3.5 text-[13.5px]">{name}
                          <button type="button" onClick={() => setEditing({ ...editing, apart: editing.apart?.filter((x) => x !== id) })} aria-label={t("gu.apart.remove", { name })} className="flex h-10 w-10 items-center justify-center rounded-full text-ink-2 hover:text-no cursor-pointer"><X size={14} /></button>
                        </li>
                      );
                    })}
                  </ul>
                )}
              </div>
              <div className="sm:col-span-2">
                <Field label={t("gu.notes")}><textarea className={`${inputCls} min-h-[80px]`} value={editing.notes} onChange={(e) => setEditing({ ...editing, notes: e.target.value })} placeholder={t("gu.notes.ph")} /></Field>
              </div>
              {editing.plusOneOf === null && (
                <div className="rounded-2xl border border-gold/35 bg-gold-soft/35 p-4 sm:col-span-2">
                  <p className="text-[14px] font-medium text-ink">{t("gu.po")}</p>
                  <div className="mt-3 grid gap-3 sm:grid-cols-2">
                    <input className={inputCls} value={plusOneDraft.name} onChange={(e) => setPlusOneDraft({ ...plusOneDraft, name: e.target.value })} placeholder={t("gu.po.ph")} aria-label={t("gu.po.name")} />
                    <select className={`${selectCls} w-full`} value={plusOneDraft.meal ?? ""} onChange={(e) => setPlusOneDraft({ ...plusOneDraft, meal: e.target.value || null })} aria-label={t("gu.po.meal")}>
                      <option value="">{t("gu.po.mealNone")}</option>
                      {menu.map((m) => <option key={m} value={m}>{mealName(m)}</option>)}
                    </select>
                  </div>
                  <p className="mt-2 text-[12.5px] text-ink-2">{t("gu.po.help")}</p>
                </div>
              )}
            </div>
            {/* a phone has no row of buttons beside the name: writing to a guest and removing them live here */}
            {!isNew && (
              <div className="mt-6 flex flex-wrap gap-x-5 gap-y-1">
                <button onClick={() => { setMessaging(editing); setMsgBody(""); setEditing(null); }} className="inline-flex min-h-11 items-center gap-1.5 text-[14px] text-bronze underline underline-offset-4 cursor-pointer"><MessageSquare size={15} strokeWidth={1.6} /> {t("gu.write")}</button>
                <button onClick={() => { remove([editing.id]); setEditing(null); }} className="inline-flex min-h-11 items-center gap-1.5 text-[14px] text-no underline underline-offset-4 cursor-pointer"><Trash2 size={15} strokeWidth={1.6} /> {t("gu.takeOff")}</button>
              </div>
            )}
            <div className="mt-7 flex justify-end gap-3">
              <button onClick={() => setEditing(null)} className={btn.ghost}>{t("pl.cancel")}</button>
              <button onClick={saveEditing} className={btn.ink}>{isNew ? t("gu.addBtn") : t("gu.save")}</button>
            </div>
          </div>
        )}
      </Modal>

      {/* message modal */}
      <Modal guard open={!!messaging} onClose={() => setMessaging(null)} label={t("gu.msg.modal")}>
        {messaging && (
          <div className="p-7 sm:p-8">
            <h2 className="flex items-center gap-2.5 font-display text-2xl text-ink"><Mail size={20} className="text-lav-deep" /> {t("gu.msg.title", { name: messaging.name.split(" ")[0] })}</h2>
            {/* Twofold has no email sending — this used to say "Delivered by email via
                Resend" and toast "Message queued" while nothing was sent. */}
            <p className="mt-1 text-[0.82rem] font-medium text-ink-mute">{t("gu.msg.how", { name: messaging.name.split(" ")[0] })}</p>
            <textarea
              className={`${inputCls} mt-5 min-h-[130px]`} value={msgBody} onChange={(e) => setMsgBody(e.target.value)}
              placeholder={t("gu.msg.ph", { name: messaging.name.split(" ")[0] })} autoFocus
            />
            <div className="mt-6 flex justify-end gap-3">
              <button onClick={() => setMessaging(null)} className={btn.ghost}>{t("pl.cancel")}</button>
              <a
                href={`mailto:?body=${encodeURIComponent(msgBody)}`}
                onClick={(e) => { if (!msgBody.trim()) { e.preventDefault(); toast(t("gu.msg.write"), undefined, "warn"); } }}
                className={btn.outline}
              >
                <Mail size={14} /> {t("gu.msg.email")}
              </a>
              <button
                onClick={async () => {
                  if (!msgBody.trim()) { toast(t("gu.msg.write"), undefined, "warn"); return; }
                  try {
                    await navigator.clipboard.writeText(msgBody);
                    toast(t("gu.msg.copied"), t("gu.msg.copied.body", { name: messaging.name.split(" ")[0] }));
                  } catch {
                    toast(t("gu.msg.copyYours"), msgBody, "info");
                  }
                  setMessaging(null);
                }}
                className={btn.ink}
              >
                <Copy size={14} /> {t("gu.msg.copy")}
              </button>
            </div>
          </div>
        )}
      </Modal>
    </div>
  );
}
