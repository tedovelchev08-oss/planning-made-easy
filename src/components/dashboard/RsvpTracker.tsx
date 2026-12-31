/**
 * Guests' replies as they arrive, and each guest's personal link.
 */
import { useCallback, useState } from "react";
import { Check, Copy, Instagram, Link2, Loader2, Mail, MessageCircle, Send } from "lucide-react";
import { Guest, MEALS, RsvpEntry, bestGuestMatch, fmtDate, timeAgo } from "../../lib/data";
import { useApp } from "../../lib/store";
import { can, guestLimit } from "../../lib/plans";
import { guestLink } from "../../lib/links";
import { sendGate } from "../../lib/sendGate";
import { playChime } from "../../lib/sound";
import { useT } from "../../lib/i18n";
import { freeChairs } from "../../lib/seating";
import { replyTotals, withAllergies } from "../../lib/replyDetails";

/* ------------------------------ RSVP tracker ------------------------------ */

/** where an answer came from; link and email are translated (inv.src.link, inv.ch.email), the rest are names */
const SOURCE_META: Record<string, { icon: typeof Link2; label: string }> = {
  link: { icon: Link2, label: "inv.src.link" },
  whatsapp: { icon: MessageCircle, label: "WhatsApp" },
  instagram: { icon: Instagram, label: "Instagram" },
  messenger: { icon: Send, label: "Messenger" },
  email: { icon: Mail, label: "inv.ch.email" },
};

/** Copies a guest's personal invite link — their name arrives pre-filled. */
function PersonalLinkButton({ guest, token }: { guest: string; token: string }) {
  const { toast, db, openUpgrade } = useApp();
  const { t } = useT();
  const [copied, setCopied] = useState(false);
  return (
    <button
      onClick={async () => {
        if (!can(db.plan, "personalLinks")) { openUpgrade("personalLinks"); return; }
        const gate = sendGate(db);
        if (gate) { openUpgrade(gate.feature); return; }
        const url = guestLink({ token });
        try {
          await navigator.clipboard.writeText(url);
          setCopied(true);
          playChime("place");
          toast(t("inv.pl.copied", { name: guest }), t("inv.pl.copied.body"));
          setTimeout(() => setCopied(false), 1800);
        } catch {
          toast(t("inv.pl.link", { name: guest }), url, "info");
        }
      }}
      aria-label={t("inv.pl.aria", { name: guest })}
      className="pl-quiet !h-9 shrink-0"
    >
      {copied ? <Check size={13} strokeWidth={2} /> : <Copy size={13} strokeWidth={1.6} />} {copied ? t("inv.copiedShort") : t("inv.copyLink")}
    </button>
  );
}

export function RsvpTracker() {
  const { db, patch, toast, openUpgrade, booting } = useApp();
  const { t } = useT();
  const mealName = (m: string) => (MEALS.includes(m) ? t(`meal.${MEALS.indexOf(m)}`) : m);
  /** an RSVP that would push the list past the plan's guest limit waits, unsynced */
  const fits = (next: Guest[]) => {
    if (next.length <= db.guests.length || next.length <= guestLimit(db.plan)) return true;
    openUpgrade("unlimitedGuests");
    return false;
  };
  const log = [...db.rsvpLog].sort((a, b) => b.at - a.at);
  const confirmed = db.guests.filter((g) => g.rsvp === "confirmed").length;
  const declined = db.guests.filter((g) => g.rsvp === "declined").length;
  const waiting = db.guests.filter((g) => g.rsvp === "pending").length;

  /** fuzzy resolution: exact → fuzzy (≥ floor) → brand-new */
  const matchFor = useCallback((e: RsvpEntry): { guest: Guest | null; score: number; exact: boolean } => {
    const exact = db.guests.find((g) => g.name.toLowerCase() === e.name.toLowerCase());
    if (exact) return { guest: exact, score: 1, exact: true };
    const m = bestGuestMatch(e.name, db.guests.filter((g) => !g.plusOneOf));
    if (m) return { guest: m.guest, score: m.score, exact: false };
    return { guest: null, score: 0, exact: false };
  }, [db.guests]);

  const unsynced = log.filter((e) => !e.synced && matchFor(e).guest !== null);

  /** the guest records an entry produces when synced: host update + optional linked plus-one */
  const buildSync = useCallback((guests: Guest[], entry: RsvpEntry, host: Guest): Guest[] => {
    const updatedHost: Guest = {
      ...host,
      rsvp: entry.answer === "yes" ? "confirmed" : "declined",
      meal: entry.meal ?? host.meal,
      dietary: withAllergies(host.dietary, entry.details?.allergies),
      notes: entry.note ? `${host.notes ? host.notes + " · " : ""}${t("inv.note.rsvp", { note: entry.note })}` : host.notes,
    };
    let out = guests.map((g) => (g.id === host.id ? updatedHost : g));
    if (entry.answer === "yes" && entry.plusOne?.trim()) {
      const poName = entry.plusOne.trim();
      if (!out.some((g) => g.plusOneOf === host.id)) {
        // beside their host while there is a chair; otherwise they wait to be placed
        const table = db.tables.find((x) => x.id === host.table), chair = table ? freeChairs(table, out)[0] : undefined;
        out = [...out, {
          id: `g-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
          name: poName, party: host.party, rsvp: "confirmed",
          meal: entry.plusOneMeal ?? null, table: chair === undefined ? null : host.table, seat: chair ?? null,
          plusOneOf: host.id, dietary: null,
          notes: t("inv.note.plusOneRsvp", { name: host.name.split(" ")[0] }),
        }];
      }
    }
    return out;
  }, [t, db.tables]);

  const apply = (entryId: string, targetId?: string) => {
    const entry = db.rsvpLog.find((e) => e.id === entryId);
    if (!entry) return;
    const host = targetId ? db.guests.find((g) => g.id === targetId) : matchFor(entry).guest;
    if (!host) return;
    const next = buildSync(db.guests, entry, host);
    if (!fits(next)) return;
    patch({
      guests: next,
      rsvpLog: db.rsvpLog.map((e) => (e.id === entryId ? { ...e, synced: true } : e)),
    });
    playChime("done");
    const po = entry.answer === "yes" && entry.plusOne?.trim() ? ` + ${entry.plusOne.trim()}` : "";
    toast(t("inv.t.counted", { name: `${entry.name}${po}` }), t("inv.t.counted.body"));
  };

  /** genuinely unknown name → create a real guest (plus their plus-one) */
  const addAsNewGuest = (entryId: string) => {
    const entry = db.rsvpLog.find((e) => e.id === entryId);
    if (!entry) return;
    const host: Guest = {
      id: `g-${Date.now()}`,
      name: entry.name.trim(), party: "S",
      rsvp: entry.answer === "yes" ? "confirmed" : "declined",
      meal: entry.meal, table: null, seat: null, plusOneOf: null, dietary: entry.details?.allergies ?? null,
      notes: entry.note ? t("inv.note.addedWith", { note: entry.note }) : t("inv.note.added"),
    };
    let guests: Guest[] = [host, ...db.guests];
    if (entry.answer === "yes" && entry.plusOne?.trim()) {
      guests = [{
        id: `g-${Date.now()}-po`,
        name: entry.plusOne.trim(), party: "S", rsvp: "confirmed",
        meal: entry.plusOneMeal ?? null, table: null, seat: null,
        plusOneOf: host.id, dietary: null,
        notes: t("inv.note.plusOne", { name: host.name.split(" ")[0] }),
      }, ...guests];
    }
    if (!fits(guests)) return;
    patch({
      guests,
      rsvpLog: db.rsvpLog.map((e) => (e.id === entryId ? { ...e, synced: true } : e)),
    });
    playChime("place");
    toast(t("inv.t.joined", { name: entry.name }), entry.plusOne ? t("inv.t.joined.po") : undefined);
  };

  /** auto-sync only confident (exact) matches; fuzzy + new wait for review */
  const syncAll = () => {
    let guests = db.guests;
    let applied = 0;
    const syncedIds: string[] = [];
    for (const e of db.rsvpLog) {
      if (e.synced) continue;
      const m = matchFor(e);
      if (!m.guest || !m.exact) continue;
      guests = buildSync(guests, e, m.guest);
      applied++;
      syncedIds.push(e.id);
    }
    if (!applied) {
      toast(t("inv.t.nothing"), t("inv.t.nothing.body"), "info");
      return;
    }
    if (!fits(guests)) return;
    patch({ guests, rsvpLog: db.rsvpLog.map((e) => (syncedIds.includes(e.id) ? { ...e, synced: true } : e)) });
    playChime("sparkle");
    toast(t("inv.t.added"), t(applied === 1 ? "inv.t.added1" : "inv.t.addedN", { n: applied }));
  };

  /** a ready-to-paste reminder — Twofold doesn't send it, the couple does */
  const remind = async () => {
    const gate = sendGate(db);
    if (gate) { openUpgrade(gate.feature); return; }
    const when = fmtDate(db.wedding.date, { month: "long", day: "numeric", year: "numeric" });
    const text = t("inv.reminder", { names: db.wedding.names, date: when, link: guestLink({ slug: db.wedding.slug, src: "link" }) });
    try {
      await navigator.clipboard.writeText(text);
      toast(t("inv.t.reminder"), t(waiting === 1 ? "inv.t.reminder1" : "inv.t.reminderN", { n: waiting }));
    } catch {
      toast(t("inv.t.copyReminder"), text, "info");
    }
  };

  const total = Math.max(1, db.guests.length);
  const totals = replyTotals(db.rsvpLog);
  /** "Red wine, Beer · Transfer for 2 · Allergies: nuts" */
  const detailsLine = (e: RsvpEntry) => [
    e.details?.drinks?.map((d) => t(`drink.${d}`)).join(", "),
    e.details?.seats ? t("inv.d.seats", { n: e.details.seats }) : "",
    e.details?.allergies ? t("inv.d.allergies", { what: e.details.allergies }) : "",
  ].filter(Boolean).join(" · ");
  const pendingWithToken = db.guests.filter((g) => g.rsvp === "pending" && g.token);

  return (
    <section aria-label={t("inv.replies")} className="space-y-5">
      {/* while the planner loads, the list is this device's last copy: say so, not as if it were final */}
      {booting ? (
        <p role="status" className="flex items-center gap-2 text-[14px] text-[var(--pl-ink-2)]">
          <Loader2 size={14} className="animate-spin" aria-hidden="true" /> {t("inv.checking")}
        </p>
      ) : (
        <p className="text-[14px] text-[var(--pl-ink-2)]">{t("inv.every")}</p>
      )}

      <div className="pl-card px-5 py-5 sm:px-6">
        <div className="grid grid-cols-3 gap-4">
          {[
            { label: t("inv.coming"), value: confirmed, dot: "bg-[#7aa06a]" },
            { label: t("inv.waiting"), value: waiting, dot: "bg-[var(--pl-gold)]" },
            { label: t("inv.cant"), value: declined, dot: "bg-[#b55a45]" },
          ].map((s) => (
            <div key={s.label} className="min-w-0">
              <p className="text-[34px] font-light leading-none tabular-nums sm:text-[40px]">{s.value}</p>
              <p className="mt-2 flex items-center gap-2 text-[13.5px] text-[var(--pl-ink-2)]"><span className={`h-2 w-2 shrink-0 rounded-full ${s.dot}`} aria-hidden="true" />{s.label}</p>
            </div>
          ))}
        </div>
        <div className="pl-meter" aria-hidden="true">
          <span className="bg-[#7aa06a]" style={{ width: `${(confirmed / total) * 100}%` }} />
          <span className="bg-[var(--pl-gold)]" style={{ width: `${(waiting / total) * 100}%` }} />
          <span className="bg-[#b55a45]" style={{ width: `${(declined / total) * 100}%` }} />
        </div>
        <div className="mt-5 flex flex-wrap gap-3">
          {unsynced.length > 0 && (
            <button onClick={syncAll} className="pl-act">{t("inv.addN", { n: unsynced.length })}</button>
          )}
          <button onClick={() => void remind()} disabled={waiting === 0} className="pl-quiet">
            <Copy size={14} strokeWidth={1.6} /> <span>{t("inv.remind", { n: waiting })}</span>
          </button>
        </div>
      </div>

      {/* what the extra questions add up to */}
      {totals && (
        <section className="pl-card" aria-label={t("inv.sum")}>
          <div className="pl-card-h">
            <h3>{t("inv.sum")}</h3>
            <small>{t("inv.sum.sub")}</small>
          </div>
          <dl className="grid gap-x-8 gap-y-5 px-5 py-5 text-[14.5px] sm:grid-cols-3 sm:px-6">
            {totals.drinks.length > 0 && (
              <div>
                <dt className="text-[13px] text-[var(--pl-ink-2)]">{t("inv.sum.drinks")}</dt>
                <dd className="mt-1.5">
                  <ul className="space-y-1">
                    {totals.drinks.map((d) => <li key={d.drink} className="flex justify-between gap-3"><span>{t(`drink.${d.drink}`)}</span><span className="tabular-nums">{d.replies}</span></li>)}
                  </ul>
                </dd>
              </div>
            )}
            {totals.seats > 0 && (
              <div>
                <dt className="text-[13px] text-[var(--pl-ink-2)]">{t("inv.sum.seats")}</dt>
                <dd className="mt-1.5 text-[28px] font-light leading-none tabular-nums">{totals.seats}</dd>
              </div>
            )}
            {totals.allergies.length > 0 && (
              <div className="min-w-0">
                <dt className="text-[13px] text-[var(--pl-ink-2)]">{t("inv.sum.allergies")}</dt>
                <dd className="mt-1.5">
                  <ul className="space-y-1">
                    {totals.allergies.map((a) => <li key={a.name} className="break-words">{a.name}: {a.text}</li>)}
                  </ul>
                </dd>
              </div>
            )}
          </dl>
        </section>
      )}

      {/* per-guest personal links: the fastest way to hear from the undecided */}
      {pendingWithToken.length > 0 && (
        <section className="pl-card" aria-label={t("inv.personal")}>
          <div className="pl-card-h">
            <h3>{t("inv.links")}</h3>
            <small>{t("inv.links.sub")}</small>
          </div>
          <ul className="grid sm:grid-cols-2">
            {pendingWithToken.slice(0, 6).map((g) => (
              <li key={g.id} className="flex items-center gap-3 border-b border-[var(--pl-line)] px-5 py-2.5 sm:px-6 sm:odd:border-r">
                <span className="min-w-0 flex-1 truncate text-[14.5px]">{g.name}</span>
                <PersonalLinkButton guest={g.name} token={g.token ?? ""} />
              </li>
            ))}
          </ul>
          {pendingWithToken.length > 6 && (
            <p className="px-5 py-3 text-[13px] text-[var(--pl-ink-2)] sm:px-6">{t("inv.links.more", { n: pendingWithToken.length - 6 })}</p>
          )}
        </section>
      )}

      {log.length === 0 ? (
        <div className="rounded-[3px] border border-dashed border-[rgb(28_26_23/.2)] px-8 py-14 text-center">
          <p className="font-display text-[24px]">{t("inv.none")}</p>
          <p className="mx-auto mt-2 max-w-sm text-[15px] text-[var(--pl-ink-2)]">{t("inv.none.body")}</p>
        </div>
      ) : (
        <section className="pl-card" aria-label={t("inv.everyAnswer")}>
          <div className="pl-card-h">
            <h3>{t("inv.everyAnswer")}</h3>
            <small className="tabular-nums">{log.length}</small>
          </div>
          <ul>
            {log.map((e) => {
              const source = SOURCE_META[e.source] ?? SOURCE_META.link;
              const Icon = source.icon;
              const m = matchFor(e);
              const yes = e.answer === "yes";
              return (
                <li key={e.id} className="pl-row flex flex-wrap items-center gap-x-4 gap-y-2 px-5 py-3.5 sm:flex-nowrap sm:px-6">
                  <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-[#e4d6bb] text-[12px] tracking-[0.04em]" aria-hidden="true">
                    {e.name.split(" ").map((w) => w[0]).slice(0, 2).join("")}
                  </span>
                  <div className="min-w-0 flex-1">
                    <p className="flex flex-wrap items-center gap-x-3 gap-y-0.5 text-[15px]">
                      <span className="truncate">{e.name}</span>
                      <span className="inline-flex items-center gap-1.5 text-[13px] text-[var(--pl-ink-2)]"><span className={`h-[7px] w-[7px] rounded-full ${yes ? "bg-[#7aa06a]" : "bg-[#b55a45]"}`} aria-hidden="true" />{yes ? t("inv.one.coming") : t("inv.one.cant")}</span>
                      {e.meal && <span className="text-[13px] text-[var(--pl-ink-2)]">{mealName(e.meal)}</span>}
                      {yes && e.plusOne && <span className="pl-who !text-[15px]">{t("inv.with", { name: e.plusOne })}</span>}
                    </p>
                    {yes && detailsLine(e) && <p className="mt-0.5 text-[13.5px] text-[var(--pl-ink-2)]">{detailsLine(e)}</p>}
                    {e.note && <p className="mt-0.5 truncate font-accent text-[16px] italic text-[var(--pl-ink-2)]">“{e.note}”</p>}
                    <p className="mt-0.5 flex items-center gap-1.5 text-[12.5px] text-[var(--pl-ink-2)]"><Icon size={12} strokeWidth={1.6} aria-hidden="true" /> {source.label.startsWith("inv.") ? t(source.label) : source.label} · {timeAgo(e.at)}</p>
                  </div>
                  <div className="flex shrink-0 items-center gap-2">
                    {e.synced ? (
                      <span className="inline-flex items-center gap-1.5 text-[13px] text-[#4f7a43]"><Check size={14} strokeWidth={2} aria-hidden="true" /> {t("inv.inList")}</span>
                    ) : m.guest && m.exact ? (
                      <button onClick={() => apply(e.id)} className="pl-quiet !h-9">{t("inv.addToList")}</button>
                    ) : m.guest ? (
                      <>
                        <span className="max-w-[150px] truncate text-[13px] text-[var(--pl-ink-2)]" title={t("inv.like", { pct: Math.round(m.score * 100), name: m.guest.name })}>{t("inv.isThis", { name: m.guest.name })}</span>
                        <button onClick={() => apply(e.id, m.guest!.id)} className="pl-quiet !h-9">{t("inv.yes")}</button>
                        <button onClick={() => addAsNewGuest(e.id)} className="pl-link !text-[13px]">{t("inv.newGuest")}</button>
                      </>
                    ) : (
                      <button onClick={() => addAsNewGuest(e.id)} className="pl-quiet !h-9">{t("inv.addAsGuest")}</button>
                    )}
                  </div>
                </li>
              );
            })}
          </ul>
        </section>
      )}
    </section>
  );
}
