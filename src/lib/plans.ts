/**
 * Plans, prices and what each one unlocks — the single place to change them.
 *
 * Twofold sells two one-time upgrades on top of a free plan that is a real
 * planner, not a demo: the conversion path is free experience → value →
 * natural limit → upgrade, never landing page → paywall.
 *
 * The internal ids stay `essential | celebration | luxe`: they are stored in
 * weddings.plan, entitlements and purchases, and Stripe metadata. Only the
 * names people see changed ("Essential" is now the free "Engaged" plan).
 *
 * api/create-checkout.ts keeps its own copy of the prices (serverless
 * functions build separately); plans.test.ts fails if the two drift apart.
 */

export type Plan = "essential" | "celebration" | "luxe";

/** Ascending. planRank() is an index into this, so the order is load-bearing. */
export const PLAN_ORDER: Plan[] = ["essential", "celebration", "luxe"];

export const planRank = (p: Plan | null): number => (p ? PLAN_ORDER.indexOf(p) : -1);

/* ------------------------------ currency ------------------------------ */

export type Currency = "eur" | "usd" | "gbp";

/**
 * The same nominal price in every currency — €49, $49, £49. This is local
 * presentation, not country pricing and not exchange-rate conversion.
 */
export const CURRENCIES: Record<Currency, { code: string; symbol: string; label: string }> = {
  eur: { code: "EUR", symbol: "€", label: "EUR €" },
  usd: { code: "USD", symbol: "$", label: "USD $" },
  gbp: { code: "GBP", symbol: "£", label: "GBP £" },
};
export const CURRENCY_ORDER: Currency[] = ["eur", "usd", "gbp"];
export const DEFAULT_CURRENCY: Currency = "eur";

const EUROZONE = new Set([
  "AT", "BE", "HR", "CY", "EE", "FI", "FR", "DE", "GR", "IE", "IT", "LV", "LT", "LU", "MT", "NL", "PT", "SK", "SI", "ES",
  "BG", // joined the euro on 1 January 2026
]);

/** Default currency for an ISO country code. Never the browser language. */
export function currencyForCountry(country: string | null | undefined): Currency {
  const c = (country ?? "").toUpperCase();
  if (c === "US") return "usd";
  if (c === "GB") return "gbp";
  if (EUROZONE.has(c)) return "eur";
  return DEFAULT_CURRENCY;
}

/** "€49", "$99", "£0" — whole amounts, symbol first, in every currency. */
export const formatPrice = (amount: number, currency: Currency) => `${CURRENCIES[currency].symbol}${amount}`;

/* ------------------------------ plans ------------------------------ */

export interface PlanInfo {
  id: Plan;
  /** what people see */
  name: string;
  /** one line of positioning; the dialogs say it in the couple's language ("plan.<id>") */
  tagline: string;
  /** why someone would choose it — the value, not a checklist */
  value: string;
  /** nominal price, the same in every currency; 0 = free */
  price: number;
  /** the price line under the amount */
  priceNote: string;
  features: string[];
  featured?: boolean;
}

export const PLANS: Record<Plan, PlanInfo> = {
  essential: {
    id: "essential",
    name: "Engaged",
    tagline: "Start planning today. Free, for as long as you like.",
    value: "The whole planner — budget, timeline, vendors, seating and your guest list — so you can feel how calm planning with Twofold is before you spend a thing.",
    price: 0,
    priceNote: "Free forever",
    features: [
      "Budget, timeline & vendors",
      "Seating chart",
      "Gift registry",
      "Up to 50 guests",
      "The Red Thread invitation, with an RSVP link",
      "Plan together with your partner",
    ],
  },
  celebration: {
    id: "celebration",
    name: "Celebration",
    tagline: "Everything you need to plan your celebration from start to finish.",
    value: "For couples planning in earnest: every guest, every invitation design, personal RSVP links, and the seating sheet your venue will ask for.",
    price: 49,
    priceNote: "One-time — no subscription",
    featured: true,
    features: [
      "Everything in Engaged",
      "Unlimited guests",
      "7 invitation designs, each a world of its own",
      "Your own photos on the invitation",
      "A personal RSVP link for every guest",
      "Drinks, transfers, allergies & notes on RSVPs",
      "Printable seating chart & guest export",
      "Share by WhatsApp, Messenger, text & email",
      "Use your own invitation design",
    ],
  },
  luxe: {
    id: "luxe",
    name: "Luxe",
    tagline: "The complete Twofold experience.",
    value: "For an invitation guests remember: every world we make, each with its own opening, and your own song inside.",
    price: 99,
    priceNote: "One-time — no subscription",
    features: [
      "Everything in Celebration",
      "All 26 invitation designs",
      "Your own song on the invitation",
      "Marble, oak & noir table finishes",
    ],
  },
};

export const planLabel = (p: Plan) => PLANS[p].name;

/**
 * What moving to `target` costs a wedding already on `current`: the full price
 * from the free plan, the difference between paid plans (nobody pays twice for
 * what they own), or null when there is nothing to buy. Mirrors checkoutPrice()
 * in api/create-checkout.ts — checkout-price.test.ts holds the two together.
 */
export function upgradePrice(target: Plan, current: Plan): number | null {
  if (planRank(target) <= planRank(current)) return null;
  return PLANS[target].price - PLANS[current].price;
}

/* ------------------------------ the founding list ------------------------------ */

/**
 * Before payments open, the upgrade window asks couples whether to tell them
 * when they can pay, at the founding price, instead of starting a checkout
 * (docs/FOUNDER-FINDINGS.md, section 10; /founding for visitors). On only
 * when VITE_FOUNDING_LIST is "1": it collects addresses, so the privacy
 * policy must say so first. api/founding-list.ts and api/create-checkout.ts
 * read the same setting.
 */
export const foundingListOpen = (): boolean => import.meta.env.VITE_FOUNDING_LIST === "1";

/** The founding offer: for the first FOUNDING.seats paying couples, or until FOUNDING.until. Said plainly, no "was" price. */
export const FOUNDING = { celebration: 39, luxe: 79, seats: 50, until: "2027-03-31" } as const;

/** The offer as the server sees it (GET /api/founding-list). `applies`: this wedding pays the founding price. */
export interface FoundingOffer { open: boolean; left: number; until: string; celebration: number; luxe: number; applies?: boolean }

/** Before the offer's last day ends (the demo, which has no server to count seats). */
export const foundingBeforeDeadline = (now = Date.now()): boolean => now <= Date.parse(`${FOUNDING.until}T23:59:59Z`);

/** what a couple would pay at the founding price, given the plan they have */
export function foundingPrice(target: Plan, current: Plan): number | null {
  if (target === "essential" || planRank(target) <= planRank(current)) return null;
  return FOUNDING[target] - (current === "essential" ? 0 : FOUNDING[current]);
}

/* ------------------------------ limits & features ------------------------------ */

/** Guests on the free plan. Existing guests above it are never hidden or removed. */
export const FREE_GUEST_LIMIT = 50;
/** From here the guest list starts mentioning the limit, kindly. */
export const FREE_GUEST_WARN_AT = 40;

export const guestLimit = (plan: Plan): number => (plan === "essential" ? FREE_GUEST_LIMIT : Infinity);

export type Feature =
  | "unlimitedGuests"
  | "allDesigns"
  | "customize"
  | "personalLinks"
  | "rsvpDetails"
  | "exports"
  | "shareKit"
  | "premiumDesigns"
  | "motion"
  | "music"
  | "premiumSkins"
  | "customDesigns";

/** Which plan unlocks each feature. The upgrade prompt's words are "feat.<feature>" in text/<lang>.ts. */
export const FEATURES: Record<Feature, { plan: Plan }> = {
  unlimitedGuests: { plan: "celebration" },
  allDesigns: { plan: "celebration" },
  customize: { plan: "celebration" },
  personalLinks: { plan: "celebration" },
  rsvpDetails: { plan: "celebration" },
  exports: { plan: "celebration" },
  shareKit: { plan: "celebration" },
  premiumDesigns: { plan: "luxe" },
  motion: { plan: "luxe" },
  music: { plan: "luxe" },
  premiumSkins: { plan: "luxe" },
  customDesigns: { plan: "celebration" },
};

export const can = (plan: Plan, feature: Feature) => planRank(plan) >= planRank(FEATURES[feature].plan);

/** The one classic design the free plan includes. Classic designs are no longer offered; couples who have one keep it. New weddings start on FREE_STUDIO. */
export const FREE_DESIGN_ID = "tp13";

/** whether a classic design is on a plan: Luxe designs need Luxe, the rest Celebration, one is free */
export const designOnPlan = (plan: Plan, design: { id: string; luxe?: boolean }) =>
  design.luxe ? can(plan, "premiumDesigns") : design.id === FREE_DESIGN_ID || can(plan, "allDesigns");
