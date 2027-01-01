/**
 * The practical side of an invitation: the extra questions a couple can ask
 * on the reply (drinks, transfer, allergies) and what guests should know
 * before they travel. Both live in invitation_config.design_data, so they
 * work on every design; the answers are stored in rsvps.details (0027).
 * Shared by the planner, the guest page and the /api functions.
 */

/** what a guest can say they'd drink; "none" is nothing alcoholic. 0027 checks the same list. */
export const DRINKS = ["sparkling", "white", "red", "beer", "spirits", "none"] as const;
export type Drink = (typeof DRINKS)[number];

export interface GuestQuestions { drinks?: boolean; transfer?: boolean; allergies?: boolean }

export interface Stay { name?: string; note?: string; url?: string }
export interface GoodToKnow { stays?: Stay[]; travel?: string; children?: string; gifts?: string }

/** a guest's answers: `seats` is how many want the transfer, 0 for "no, thank you" */
export interface ReplyDetails { drinks?: Drink[]; seats?: number; allergies?: string }

export const DETAIL_LIMITS = { stays: 6, stayName: 80, stayNote: 160, url: 300, text: 400, allergies: 200, seats: 12 } as const;

/** a menu is a handful of dishes; the database keeps a guest's choice to 80 characters */
export const MENU_LIMITS = { dishes: 8, dish: 60 } as const;

const line = (v: unknown, max: number) => (typeof v === "string" ? v.trim().slice(0, max) : "");

/** A web address as people type it ("hotel-lago.it" counts), or "" when it isn't one. */
export function webLink(v: unknown): string {
  const s = line(v, DETAIL_LIMITS.url);
  if (!s) return "";
  const full = /^https?:\/\//i.test(s) ? s : /^[a-z][a-z0-9+.-]*:(?!\d)/i.test(s) ? "" : `https://${s}`;
  try {
    const u = new URL(full);
    return /^https?:$/.test(u.protocol) && u.hostname.includes(".") ? u.href : "";
  } catch {
    return "";
  }
}

/** the questions the couple switched on, or null when there are none */
export function questionsOf(q: GuestQuestions | null | undefined): Required<GuestQuestions> | null {
  const out = { drinks: q?.drinks === true, transfer: q?.transfer === true, allergies: q?.allergies === true };
  return out.drinks || out.transfer || out.allergies ? out : null;
}

/** The dishes guests choose from, as the couple wrote them (design_data.menu): blanks and repeats dropped. */
export function menuOf(menu: unknown): string[] {
  const out: string[] = [];
  for (const d of Array.isArray(menu) ? menu : []) {
    const dish = line(d, MENU_LIMITS.dish);
    if (dish && !out.some((x) => x.toLowerCase() === dish.toLowerCase())) out.push(dish);
  }
  return out.slice(0, MENU_LIMITS.dishes);
}

export interface GoodToKnowShown { stays: Required<Stay>[]; travel: string; children: string; gifts: string }

/** what guests see of it: empty lines dropped, only web links kept; null when there's nothing to say */
export function goodToKnowOf(g: GoodToKnow | null | undefined): GoodToKnowShown | null {
  const stays = (Array.isArray(g?.stays) ? g!.stays! : [])
    .map((s) => ({ name: line(s?.name, DETAIL_LIMITS.stayName), note: line(s?.note, DETAIL_LIMITS.stayNote), url: webLink(s?.url) }))
    .filter((s) => s.name)
    .slice(0, DETAIL_LIMITS.stays);
  const travel = line(g?.travel, DETAIL_LIMITS.text), children = line(g?.children, DETAIL_LIMITS.text), gifts = line(g?.gifts, DETAIL_LIMITS.text);
  return stays.length || travel || children || gifts ? { stays, travel, children, gifts } : null;
}

/** A tap on a drink: "nothing alcoholic" and the others rule each other out. */
export function toggleDrink(list: Drink[], d: Drink): Drink[] {
  if (list.includes(d)) return list.filter((x) => x !== d);
  return d === "none" ? ["none"] : [...list.filter((x) => x !== "none"), d];
}

/** The answers as sent to /api/rsvp: null when there are none, undefined when they can't be read. */
export function parseDetails(v: unknown): ReplyDetails | null | undefined {
  if (v == null) return null;
  if (typeof v !== "object" || Array.isArray(v)) return undefined;
  const b = v as Record<string, unknown>;
  const out: ReplyDetails = {};
  if (b.drinks != null) {
    if (!Array.isArray(b.drinks) || b.drinks.some((d) => !(DRINKS as readonly unknown[]).includes(d))) return undefined;
    const drinks = DRINKS.filter((d) => (b.drinks as unknown[]).includes(d));
    if (drinks.length) out.drinks = drinks;
  }
  if (b.seats != null) {
    if (!Number.isInteger(b.seats) || (b.seats as number) < 0 || (b.seats as number) > DETAIL_LIMITS.seats) return undefined;
    out.seats = b.seats as number;
  }
  if (b.allergies != null) {
    if (typeof b.allergies !== "string" || b.allergies.trim().length > DETAIL_LIMITS.allergies) return undefined;
    if (b.allergies.trim()) out.allergies = b.allergies.trim();
  }
  return Object.keys(out).length ? out : null;
}
