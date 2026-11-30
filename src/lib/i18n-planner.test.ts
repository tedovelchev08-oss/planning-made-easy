import { describe, it, expect } from "vitest";
import { PLANNER_TEXT } from "./i18n-planner";
import { GUEST_TEXT } from "./i18n-guest";
import { translate } from "./i18n";
import { PHASES } from "./data";

/** The planner speaks the couple's language, all of what is translated so far. */
describe("planner translations", () => {
  const keys = Object.keys(PLANNER_TEXT.en);

  for (const [lang, dict] of Object.entries(PLANNER_TEXT)) {
    it(`${lang} has every line, with the same {tokens}`, () => {
      expect(Object.keys(dict).sort()).toEqual([...keys].sort());
      const tokens = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort();
      for (const k of keys) {
        expect(tokens(dict[k]), `${lang} ${k}`).toEqual(tokens(PLANNER_TEXT.en[k]));
        expect(dict[k].trim(), `${lang} ${k}`).not.toBe("");
      }
    });
  }

  it("never reuses a guest-page key", () => {
    for (const k of keys) expect(GUEST_TEXT.en[k], k).toBeUndefined();
  });

  it("names every timeline stage", () => {
    for (const p of PHASES) {
      expect(PLANNER_TEXT.en[`tl.${p.id}`]).toBeTruthy();
      expect(PLANNER_TEXT.en[`tl.${p.id}.hint`]).toBeTruthy();
    }
  });

  it("speaks the wedding's language", () => {
    expect(translate("fr-FR", "pl.sync.saved")).toBe("Enregistré");
    expect(translate("de-DE", "ov.daysToGo", { n: 40 })).toBe("noch 40 Tage");
    expect(translate("it-IT", "bu.leftAmt", { amount: "€600" })).toBe("restano €600");
  });
});
