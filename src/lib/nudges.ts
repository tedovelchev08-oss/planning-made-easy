import type { Db } from "./store";
import { fmtDate, fmtMoney, toDayKey } from "./data";
import { translate } from "./i18n";

/**
 * Reminders (Block 22): what deserves the couple's attention today, worked
 * out from their own plan. Pure, so it's easy to test, and so the assistant
 * (Block 21) can later say the same things in its own voice.
 *
 * Every reminder has a stable id. Hiding one hides it for the rest of the
 * day (it comes back tomorrow if it still applies); a milestone, once
 * hidden, stays hidden.
 */
export type NudgeTone = "urgent" | "attention" | "celebrate" | "tip";

export interface Nudge {
  id: string;
  tone: NudgeTone;
  title: string;
  body: string;
  action?: { label: string; to: string };
  /** milestones are one-off: hiding them is for good */
  once?: boolean;
}

/** whole days from `from` to `to` (both "YYYY-MM-DD") */
export function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(`${to}T00:00:00Z`) - Date.parse(`${from}T00:00:00Z`)) / 86400000);
}

/** days before the wedding that get a line of their own (re.m<days>, re.m<days>.body) */
export const MILESTONES = [180, 100, 60, 30, 14, 7, 1, 0];

const ORDER: Record<NudgeTone, number> = { urgent: 0, attention: 1, celebrate: 2, tip: 3 };

type Say = (key: string, vars?: Record<string, string | number>) => string;

/** in the couple's language: `t` is useT()'s; the couple's own words (tasks, vendors, names) stay as typed */
export function nudgesFor(db: Db, today: string, t: Say = (k, v) => translate("en-US", k, v)): Nudge[] {
  const list = (names: string[]) =>
    names.length < 2 ? names.join("")
      : names.length === 2 ? t("re.and", { a: names[0], b: names[1] })
        : t("re.more", { names: names.slice(0, 2).join(", "), n: names.length - 2 });
  const out: Nudge[] = [];
  const toWedding = db.wedding.date ? daysBetween(today, toDayKey(db.wedding.date)) : null;

  // tasks: overdue, then due in the next 3 days
  const open = db.tasks.filter((x) => !x.done && x.due);
  const overdue = open.filter((x) => daysBetween(today, x.due!) < 0);
  const soon = open.filter((x) => { const d = daysBetween(today, x.due!); return d >= 0 && d <= 3; });
  if (overdue.length) {
    out.push({
      id: "tasks-overdue", tone: "urgent",
      title: overdue.length === 1 ? t("re.overdue.one") : t("re.overdue", { n: overdue.length }),
      body: list(overdue.map((x) => t("re.task", { task: x.title }))),
      action: { label: t("re.openTimeline"), to: "/planner/timeline" },
    });
  }
  if (soon.length) {
    out.push({
      id: "tasks-soon", tone: "attention",
      title: soon.length === 1 ? t("re.soon.one") : t("re.soon", { n: soon.length }),
      body: list(soon.map((x) => t(daysBetween(today, x.due!) === 0 ? "re.taskToday" : "re.task", { task: x.title }))),
      action: { label: t("re.openTimeline"), to: "/planner/timeline" },
    });
  }

  // vendor payments: overdue, or due within a week (each one named)
  for (const v of db.vendors) {
    if (v.status === "Declined") continue;
    v.payments.forEach((p, i) => {
      if (p.paid || !p.due) return;
      const d = daysBetween(today, p.due);
      if (d > 7) return;
      out.push({
        id: `payment:${v.id}:${i}:${p.due}`,
        tone: d < 0 ? "urgent" : "attention",
        title: t(d < 0 ? "re.pay.late" : d === 0 ? "re.pay.today" : d === 1 ? "re.pay.tomorrow" : "re.pay.in", { name: v.company, n: d }),
        // midday: a bare day is midnight UTC, the evening before in the Americas
        body: t("re.pay.body", { label: p.label, amount: fmtMoney(p.amount), date: fmtDate(`${p.due}T12:00:00`, { day: "numeric", month: "long" }) }),
        action: { label: t("re.openVendors"), to: "/planner/vendors" },
      });
    });
  }

  // guests' answers waiting to be added to the guest list
  const waiting = db.rsvpLog.filter((e) => !e.synced);
  if (waiting.length) {
    out.push({
      id: "rsvps-waiting", tone: "attention",
      title: waiting.length === 1 ? t("re.rsvp.one") : t("re.rsvp", { n: waiting.length }),
      body: t(waiting.length === 1 ? "re.rsvp.body.one" : "re.rsvp.body", { names: list(waiting.map((e) => e.name)) }),
      action: { label: t("re.review"), to: "/planner/invitation?tab=replies" },
    });
  }

  if (toWedding !== null && toWedding >= 0) {
    // the milestone of the moment (a few days' grace for the big ones)
    const m = MILESTONES.find((x) => toWedding <= x && toWedding >= x - (x >= 30 ? 3 : 0));
    if (m !== undefined) out.push({ id: `milestone:${m}`, tone: "celebrate", title: t(`re.m${m}`), body: t(`re.m${m}.body`), once: true });

    // setup gaps that matter as the day gets closer
    if (db.guests.length === 0 && toWedding <= 300) {
      out.push({
        id: "no-guests", tone: "tip", title: t("re.noGuests"),
        body: t("re.noGuests.body"),
        action: { label: t("re.addGuests"), to: "/planner/guests" },
      });
    }
    if (db.guests.length > 0 && !db.invitation.live && toWedding <= 120) {
      out.push({
        id: "invitation-closed", tone: "tip", title: t("re.closed"),
        body: t("re.closed.body"),
        action: { label: t("re.openInvitation"), to: "/planner/invitation" },
      });
    }
  }

  return out.sort((a, b) => ORDER[a.tone] - ORDER[b.tone]);
}

/* ------------------------------ what's been hidden ------------------------------ */

export interface NudgeState {
  /** id → the day it was hidden on, or "always" for one-off reminders */
  hidden: Record<string, string>;
  /** the day the pop-up was last shown */
  popupDay?: string;
}

export const nudgeKey = (weddingId: string | null) => `luma.reminders.${weddingId ?? "demo"}`;

export function loadNudgeState(weddingId: string | null): NudgeState {
  try {
    const s = JSON.parse(localStorage.getItem(nudgeKey(weddingId)) ?? "null") as NudgeState | null;
    return s && typeof s.hidden === "object" ? s : { hidden: {} };
  } catch {
    return { hidden: {} };
  }
}

export function saveNudgeState(weddingId: string | null, s: NudgeState): void {
  try { localStorage.setItem(nudgeKey(weddingId), JSON.stringify(s)); } catch { /* private mode: forgotten on reload */ }
}

export const visibleNudges = (all: Nudge[], s: NudgeState, today: string) =>
  all.filter((n) => s.hidden[n.id] !== "always" && s.hidden[n.id] !== today);

/** hide for today, or for good if it's a one-off */
export const hideNudge = (s: NudgeState, n: Nudge, today: string): NudgeState =>
  ({ ...s, hidden: { ...s.hidden, [n.id]: n.once ? "always" : today } });
