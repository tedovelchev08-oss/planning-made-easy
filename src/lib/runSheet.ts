import type { RunStep, Vendor } from "./data";
import { formatLocale } from "./format";

/**
 * The wedding day, hour by hour: who does what, where and when. For the couple
 * and the people who work that day; guests never see it (weddings.run_sheet,
 * 0029, which get_public_wedding doesn't name).
 */
export const RUN_LIMITS = { steps: 60, title: 120, place: 80, who: 80 };

const NIGHT = 5 * 60; // what happens before five in the morning still belongs to the party
const minutes = (time: string): number => {
  const m = /^(\d{1,2}):(\d{2})/.exec(time);
  if (!m) return Infinity;
  const n = Number(m[1]) * 60 + Number(m[2]);
  return n < NIGHT ? n + 1440 : n;
};

/** in the order of the day; steps without a time come last, as they were added */
export const inOrder = (steps: RunStep[]): RunStep[] =>
  steps.map((s, i) => ({ s, i })).sort((a, b) => minutes(a.s.time) - minutes(b.s.time) || a.i - b.i).map((x) => x.s);

/** "16:30" as the couple's country writes it */
export const hourOf = (time: string, locale = formatLocale()): string => {
  const m = /^(\d{1,2}):(\d{2})/.exec(time);
  if (!m) return time;
  return new Date(Date.UTC(2000, 0, 1, Number(m[1]), Number(m[2]))).toLocaleTimeString(locale, { hour: "numeric", minute: "2-digit", timeZone: "UTC" });
};

const at = (min: number) => {
  const m = ((min % 1440) + 1440) % 1440;
  return `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;
};

type Moment = { time?: string; title?: string; venue?: string };
type Say = (key: string, vars?: Record<string, string | number>) => string;

/**
 * A first draft to change: what usually comes before the ceremony, then the
 * couple's own hours from their invitation (or a usual day, without any), with
 * the people they have already booked.
 */
export function usualDay(moments: Moment[] | undefined, vendors: Vendor[], t: Say, id: () => string): RunStep[] {
  const mine = (moments ?? []).filter((m) => /^\d{1,2}:\d{2}/.test(m.time ?? "") && m.title?.trim());
  const start = mine.length ? Math.min(...mine.map((m) => minutes(m.time!))) : 16 * 60;
  const by = (...kinds: string[]) => vendors.find((v) => v.status === "Booked" && kinds.includes(v.category))?.company ?? "";
  const step = (min: number, title: string, who = "", place = ""): RunStep => ({ id: id(), time: at(min), title, place, who });
  const before = [
    step(start - 360, t("dy.u.hair"), by("Beauty")),
    step(start - 210, t("dy.u.flowers"), by("Florist")),
    step(start - 180, t("dy.u.photos"), by("Photographer")),
    step(start - 90, t("dy.u.dress")),
    step(start - 60, t("dy.u.sound"), by("DJ / Band")),
    step(start - 30, t("dy.u.guests")),
  ];
  const after = mine.length
    ? mine.map((m) => ({ ...step(0, m.title!.trim(), "", m.venue?.trim() ?? ""), time: at(minutes(m.time!)) }))
    : [
      step(start, t("dy.u.ceremony")), step(start + 45, t("dy.u.drinks"), by("Catering")), step(start + 150, t("dy.u.dinner"), by("Catering")),
      step(start + 270, t("dy.u.dance"), by("DJ / Band")), step(start + 330, t("dy.u.cake")), step(start + 540, t("dy.u.end"), by("Transportation")),
    ];
  return inOrder([...before, ...after]);
}

/** the whole day as a message, to paste to the band or the photographer */
export const runText = (head: string, steps: RunStep[], locale?: string): string =>
  [head, "", ...inOrder(steps).map((s) => `${s.time ? `${hourOf(s.time, locale)}  ` : ""}${s.title}${[s.place, s.who].filter(Boolean).map((x) => ` · ${x}`).join("")}`)].join("\n");
