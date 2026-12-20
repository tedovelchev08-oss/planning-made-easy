import { DRINKS, type Drink } from "../../api/_lib/guestDetails";
import type { RsvpEntry } from "./data";

/** What the replies add up to, for the caterer and the driver. */
export interface ReplyTotals {
  drinks: { drink: Drink; replies: number }[];
  seats: number;
  allergies: { name: string; text: string }[];
}

/** A guest who answered twice counts once, with their latest answer. Null when the extra questions have no answers to add up. */
export function replyTotals(log: RsvpEntry[]): ReplyTotals | null {
  const latest = new Map<string, RsvpEntry>();
  for (const e of log) {
    const who = e.name.trim().toLowerCase();
    const had = latest.get(who);
    if (!had || e.at > had.at) latest.set(who, e);
  }
  const coming = [...latest.values()].filter((e) => e.answer === "yes" && e.details);
  const out: ReplyTotals = {
    drinks: DRINKS.map((drink) => ({ drink, replies: coming.filter((e) => e.details?.drinks?.includes(drink)).length })).filter((d) => d.replies > 0),
    seats: coming.reduce((n, e) => n + (e.details?.seats ?? 0), 0),
    allergies: coming.flatMap((e) => (e.details?.allergies ? [{ name: e.name, text: e.details.allergies }] : [])),
  };
  return out.drinks.length || out.seats || out.allergies.length ? out : null;
}

/** a guest's dietary note once their reply is added: what the couple wrote stays */
export function withAllergies(dietary: string | null, allergies: string | undefined): string | null {
  if (!allergies) return dietary;
  if (!dietary) return allergies;
  return dietary.toLowerCase().includes(allergies.toLowerCase()) ? dietary : `${dietary}, ${allergies}`;
}
