import { MEALS, type Guest } from "./data";
import { menuOf } from "../../api/_lib/guestDetails";
import type { InvitationConfig } from "./storeData";

type T = (key: string, vars?: Record<string, string | number>) => string;

/** A dish as it's shown. The demo's four are stored in English and read in the wedding's language; a couple's own are left as written. */
export const mealName = (meal: string | null | undefined, t: T): string =>
  !meal ? "" : MEALS.includes(meal) ? t(`meal.${MEALS.indexOf(meal)}`) : meal;

/** The dishes to choose from in the planner: the couple's menu, then any other dish a guest already has. */
export function dishes(db: { invitation: Pick<InvitationConfig, "designData">; guests: Pick<Guest, "meal">[] }): string[] {
  const menu = menuOf(db.invitation.designData?.menu);
  const other = new Set(db.guests.map((g) => g.meal?.trim() ?? "").filter((m) => m && !menu.includes(m)));
  return [...menu, ...[...other].sort((a, b) => a.localeCompare(b))];
}

/** What the menu window saves: the dishes, and every guest whose dish was renamed. A dish taken off stays with guests who chose it. */
export function renameDishes<G extends Pick<Guest, "meal">>(guests: G[], rows: { was: string | null; now: string }[]): G[] {
  const to = new Map(rows.filter((r) => r.was && r.now && r.was !== r.now).map((r) => [r.was as string, r.now]));
  return to.size ? guests.map((g) => (g.meal && to.has(g.meal) ? { ...g, meal: to.get(g.meal)! } : g)) : guests;
}
