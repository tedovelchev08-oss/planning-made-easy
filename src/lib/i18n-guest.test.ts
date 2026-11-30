import { describe, it, expect } from "vitest";
import { GUEST_TEXT } from "./i18n-guest";
import { dictionaryFor, translate } from "./i18n";
import { MEALS } from "./data";

/** The guest's page speaks the couple's language, all of it. */
describe("guest page translations", () => {
  const keys = Object.keys(GUEST_TEXT.en);

  for (const [lang, dict] of Object.entries(GUEST_TEXT)) {
    it(`${lang} has every line, with the same {tokens}`, () => {
      expect(Object.keys(dict).sort()).toEqual([...keys].sort());
      for (const k of keys) {
        const tokens = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort();
        expect(tokens(dict[k]), `${lang} ${k}`).toEqual(tokens(GUEST_TEXT.en[k]));
        expect(dict[k].trim(), `${lang} ${k}`).not.toBe("");
      }
    });
  }

  it("names every meal the reply form offers", () => {
    MEALS.forEach((_, i) => expect(GUEST_TEXT.en[`meal.${i}`]).toBeTruthy());
  });

  it("reads the wedding's locale, then its language, then English", () => {
    expect(translate("it-IT", "guest.join")).toBe("Sarai dei nostri?");
    expect(translate("fr-CA", "guest.join")).toBe("Serez-vous des nôtres ?");
    expect(translate("de", "guest.send")).toBe("Antwort senden");
    expect(translate("pt-BR", "guest.join")).toBe("Will you join us?");
    expect(dictionaryFor(undefined)["guest.join"]).toBe("Will you join us?");
  });

  it("fills in names", () => {
    expect(translate("es-ES", "guest.done.seatPlus", { name: "Priya", plus: "Sam" })).toBe("Priya, te guardamos un sitio, y otro para Sam.");
  });
});
