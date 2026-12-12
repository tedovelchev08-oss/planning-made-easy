import { describe, it, expect } from "vitest";
import enBuiltIn from "./text/en";
import enPlanner from "./text/en-planner";
import fr from "./text/fr";
import es from "./text/es";
import de from "./text/de";
import it_ from "./text/it";
import { dictionaryFor, loadLocale, spoken, translate } from "./i18n";
import { MEALS, PHASES } from "./data";
import { MILESTONES } from "./nudges";
import { FEATURES, PLANS, PLAN_ORDER } from "./plans";
import { STUDIO_DESIGNS, STUDIO_TRACKS } from "../../api/_lib/studioDesigns";

/**
 * The guest page and the planner speak the couple's language: every language
 * has every line, and the ones that aren't English arrive only when needed.
 */
const LANGS = { fr, es, de, it: it_ };
const en: Record<string, string> = { ...enBuiltIn, ...enPlanner };
const tokens = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort();

describe("translations", () => {
  const keys = Object.keys(en);

  it("English built in and English loaded with the planner never name the same line", () => {
    expect(Object.keys(enPlanner).filter((k) => k in enBuiltIn)).toEqual([]);
  });

  for (const [lang, text] of Object.entries(LANGS)) {
    it(`${lang} has every line, with the same {tokens}`, () => {
      expect(Object.keys(text).sort()).toEqual([...keys].sort());
      for (const k of keys) {
        expect(tokens(text[k]), `${lang} ${k}`).toEqual(tokens(en[k]));
        expect(text[k].trim(), `${lang} ${k}`).not.toBe("");
      }
    });
  }

  it("the guest page names the planner's switch as the planner does", () => {
    for (const text of [en, ...Object.values(LANGS)]) expect(text["guest.closed.owner"]).toContain(text["inv.open"]);
  });

  it("describes every plan as the pricing page does, and every paid feature", () => {
    for (const id of PLAN_ORDER) expect(en[`plan.${id}`]).toBe(PLANS[id].tagline);
    // the guest limit has words of its own (up.limit)
    for (const f of Object.keys(FEATURES).filter((x) => x !== "unlimitedGuests")) {
      expect(en[`feat.${f}`]).toBeTruthy();
      expect(en[`feat.${f}.body`]).toBeTruthy();
    }
  });

  it("has every studio design's planner line: description, fields, hints, examples, choices, music", () => {
    const lines = new Set<string>(STUDIO_TRACKS.map((tr) => tr.name));
    for (const d of STUDIO_DESIGNS) {
      lines.add(d.blurb);
      for (const tr of d.tracks ?? []) lines.add(tr.name);
      for (const p of d.extras?.photos ?? []) { lines.add(p.label); if (p.hint) lines.add(p.hint); }
      for (const x of d.extras?.texts ?? []) { lines.add(x.label); lines.add(x.placeholder); }
      for (const c of d.extras?.choices ?? []) { lines.add(c.label); for (const o of c.options) lines.add(o.label); }
    }
    const missing = [...lines].filter((l) => en[`sd.${l}`] !== l);
    expect(missing).toEqual([]);
  });

  it("names every meal, timeline stage and milestone", () => {
    for (const d of MILESTONES) {
      expect(en[`re.m${d}`]).toBeTruthy();
      expect(en[`re.m${d}.body`]).toBeTruthy();
    }
    MEALS.forEach((_, i) => expect(en[`meal.${i}`]).toBeTruthy());
    for (const p of PHASES) {
      expect(en[`tl.${p.id}`]).toBeTruthy();
      expect(en[`tl.${p.id}.hint`]).toBeTruthy();
    }
  });

  it("English is there from the start; another language once it has loaded", async () => {
    expect(translate("en-GB", "guest.join")).toBe("Will you join us?");
    await loadLocale("it-IT");
    expect(translate("it-IT", "guest.join")).toBe("Sarai dei nostri?");
    await loadLocale("fr-CA");
    expect(translate("fr-CA", "guest.join")).toBe("Serez-vous des nôtres ?");
    await loadLocale("de");
    expect(translate("de", "ov.daysToGo", { n: 40 })).toBe("noch 40 Tage");
    await loadLocale("en-US");
    expect(translate("en-US", "se.full", { table: "Table 4" })).toBe("Table 4 is full");
  });

  it("a language Twofold doesn't speak reads English", async () => {
    await loadLocale("pt-BR");
    expect(translate("pt-BR", "guest.join")).toBe("Will you join us?");
    expect(dictionaryFor(undefined)["guest.join"]).toBe("Will you join us?");
  });

  it("fills in names", async () => {
    await loadLocale("es-ES");
    expect(translate("es-ES", "guest.done.seatPlus", { name: "Priya", plus: "Sam" })).toBe("Priya, te guardamos un sitio, y otro para Sam.");
  });

  it("answers a browser in its language, whatever the region", () => {
    expect(["fr", "fr-CA", "de-AT", "es-MX", "it-IT", "en-GB", "nl-NL", "", null].map(spoken))
      .toEqual(["fr-FR", "fr-FR", "de-DE", "es-ES", "it-IT", "en-US", "en-US", "en-US", "en-US"]);
  });
});
