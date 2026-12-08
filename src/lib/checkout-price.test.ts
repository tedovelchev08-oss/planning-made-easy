import { describe, it, expect } from "vitest";
import { PRICES, CURRENCIES, FOUNDING as SERVER_FOUNDING, checkoutPrice, foundingOpen } from "../../api/create-checkout";
import { PLANS, PLAN_ORDER, CURRENCY_ORDER, FOUNDING, foundingPrice, upgradePrice } from "./plans";

describe("server prices match the plans people see", () => {
  it("charges exactly the displayed price, in minor units", () => {
    expect(PRICES.celebration.amount).toBe(PLANS.celebration.price * 100);
    expect(PRICES.luxe.amount).toBe(PLANS.luxe.price * 100);
  });

  it("supports exactly the currencies the picker offers", () => {
    expect([...CURRENCIES]).toEqual(CURRENCY_ORDER);
  });
});

describe("checkoutPrice", () => {
  it("charges the full price from the free plan, in the chosen currency", () => {
    expect(checkoutPrice("celebration", "gbp", "essential")).toMatchObject({ amount: 4900, currency: "gbp", lookupKey: "luma_v2_celebration_gbp" });
    expect(checkoutPrice("luxe", "usd", "essential")).toMatchObject({ amount: 9900, currency: "usd", lookupKey: "luma_v2_luxe_usd" });
  });

  it("charges only the difference to upgrade Celebration to Luxe", () => {
    const p = checkoutPrice("luxe", "eur", "celebration");
    expect(p).toMatchObject({ amount: 5000, lookupKey: "luma_v2_luxe_from_celebration_eur" });
    expect(p?.name).toMatch(/upgrade/i);
  });

  it("sells nothing a wedding already has, or a downgrade", () => {
    expect(checkoutPrice("celebration", "eur", "celebration")).toBeNull();
    expect(checkoutPrice("celebration", "eur", "luxe")).toBeNull();
    expect(checkoutPrice("luxe", "eur", "luxe")).toBeNull();
  });

  it("never sells the free plan, an unknown plan or an unknown currency", () => {
    expect(checkoutPrice("essential", "eur", "essential")).toBeNull();
    expect(checkoutPrice("platinum", "eur", "essential")).toBeNull();
    expect(checkoutPrice("celebration", "jpy", "essential")).toBeNull();
  });
});

describe("founding prices", () => {
  it("the server's offer is the one people see", () => {
    expect(SERVER_FOUNDING).toEqual({ celebration: FOUNDING.celebration * 100, luxe: FOUNDING.luxe * 100, seats: FOUNDING.seats, until: FOUNDING.until });
  });

  it("charge the founding price, and the founding difference to upgrade, under their own Stripe prices", () => {
    expect(checkoutPrice("celebration", "eur", "essential", true)).toMatchObject({ amount: 3900, founding: true, lookupKey: "luma_v2_founding_celebration_eur" });
    expect(checkoutPrice("luxe", "usd", "essential", true)).toMatchObject({ amount: 7900, lookupKey: "luma_v2_founding_luxe_usd" });
    expect(checkoutPrice("luxe", "eur", "celebration", true)).toMatchObject({ amount: 4000, lookupKey: "luma_v2_founding_luxe_from_celebration_eur" });
    expect(checkoutPrice("celebration", "eur", "celebration", true)).toBeNull();
  });

  it("are open until the end of the last day, while seats are left", () => {
    const last = Date.parse(`${FOUNDING.until}T22:00:00Z`);
    expect(foundingOpen(last, 0)).toBe(true);
    expect(foundingOpen(last, FOUNDING.seats - 1)).toBe(true);
    expect(foundingOpen(last, FOUNDING.seats)).toBe(false);
    expect(foundingOpen(Date.parse(`${FOUNDING.until}T23:59:59Z`) + 1000, 0)).toBe(false);
  });

  it("the founding price shown is the founding price charged", () => {
    for (const current of PLAN_ORDER) {
      for (const target of PLAN_ORDER) {
        const shown = foundingPrice(target, current);
        const charged = target === "essential" ? null : checkoutPrice(target, "eur", current, true);
        if (shown === null) expect(charged).toBeNull();
        else expect(charged?.amount).toBe(shown * 100);
      }
    }
  });
});

describe("the price shown is the price charged", () => {
  it("for every plan a wedding could move to, from every plan it could be on", () => {
    for (const current of PLAN_ORDER) {
      for (const target of PLAN_ORDER) {
        const shown = upgradePrice(target, current);
        const charged = target === "essential" ? null : checkoutPrice(target, "eur", current);
        if (shown === null || shown === 0) expect(charged).toBeNull();
        else expect(charged?.amount).toBe(shown * 100);
      }
    }
  });
});
