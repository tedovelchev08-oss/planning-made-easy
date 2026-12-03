import type { PhaseId, Task } from "./data";
import { translate } from "./i18n";

/**
 * The plan a new couple opens on. Each step sits in its phase with a due
 * date counted back from the wedding; steps whose date has already passed
 * keep no date (they're still worth doing, just not on a deadline). The
 * first three of the stage they're in get "this week", so the Overview
 * never opens empty.
 *
 * Each step's words are in text/<lang>.ts, "st.<step>".
 * The first steps of each phase are the ones "begin your plan" names
 * (src/pages/Auth.tsx, FIRST_STEPS); keep the two in step.
 */
const STEPS: [phase: PhaseId, step: string, daysBefore: number][] = [
  ["p12", "budget", 400],
  ["p12", "guests", 390],
  ["p12", "venues", 380],
  ["p12", "ideas", 370],
  ["p9", "venue", 300],
  ["p9", "photo", 290],
  ["p9", "tasting", 280],
  ["p9", "officiant", 270],
  ["p6", "save", 200],
  ["p6", "hair", 190],
  ["p6", "hotels", 185],
  ["p6", "wear", 180],
  ["p6", "honeymoon", 170],
  ["p3", "invites", 100],
  ["p3", "rings", 95],
  ["p3", "music", 90],
  ["p3", "menu", 80],
  ["p3", "seating", 70],
  ["p1", "chase", 30],
  ["p1", "fitting", 25],
  ["p1", "vows", 20],
  ["p1", "numbers", 14],
  ["fw", "arrivals", 7],
  ["fw", "schedule", 5],
  ["fw", "pack", 2],
  ["wd", "holder", 0],
];

const dayKey = (d: Date) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

/**
 * The starter plan for a wedding on `weddingIso`, as of `today`. Titles are saved
 * in `locale` and are the couple's own from then on: load the language first.
 */
export function starterTasks(weddingIso: string, today = new Date(), locale = "en-US"): Task[] {
  const wedding = new Date(weddingIso);
  const start = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  const tasks: Task[] = STEPS.map(([phase, step, daysBefore], i) => {
    const due = new Date(wedding.getFullYear(), wedding.getMonth(), wedding.getDate() - daysBefore);
    return {
      id: `starter-${i}`,
      title: translate(locale, `st.${step}`),
      phase,
      done: false,
      assignee: "B",
      ...(due >= start ? { due: dayKey(due) } : {}),
    };
  });
  // this week: the first three steps of the stage they're in, the same
  // three "begin your plan" showed them
  const months = (wedding.getTime() - start.getTime()) / 864e5 / 30.4;
  const now: PhaseId = months >= 12 ? "p12" : months >= 9 ? "p9" : months >= 6 ? "p6" : months >= 3 ? "p3" : "p1";
  for (const t of tasks.filter((x) => x.phase === now).slice(0, 3)) t.week = true;
  return tasks;
}
