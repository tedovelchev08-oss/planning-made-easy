import { describe, it, expect } from "vitest";
import { readFileSync } from "node:fs";
import { STUDIO_DESIGNS, toInvitationData } from "../../api/_lib/studioDesigns";

/** what public/designs/_shared/i18n/<lang>.js puts on window */
function dictionary(lang: string): Record<string, string> {
  const src = readFileSync(`public/designs/_shared/i18n/${lang}.js`, "utf8");
  const win: { TWOFOLD_DESIGN_TEXT?: Record<string, string> } = {};
  new Function("window", src)(win);
  return win.TWOFOLD_DESIGN_TEXT ?? {};
}
const tokens = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort().join(",");

describe("the studio designs' dictionaries", () => {
  const LANGS = ["fr", "de", "es", "it"];
  const french = dictionary("fr");

  it("have lines", () => {
    expect(Object.keys(french).length).toBeGreaterThan(50);
  });

  it.each(LANGS)("%s has every line the others have, and nothing empty", (lang) => {
    const d = dictionary(lang);
    expect(Object.keys(d).sort()).toEqual(Object.keys(french).sort());
    for (const [en, line] of Object.entries(d)) expect(line.trim(), en).not.toBe("");
  });

  it.each(LANGS)("%s keeps every {token}", (lang) => {
    for (const [en, line] of Object.entries(dictionary(lang))) expect(tokens(line), en).toBe(tokens(en));
  });
});

describe("the invitation's language reaches the design", () => {
  const celestial = STUDIO_DESIGNS.find((d) => d.id === "celestial")!;
  const base = { slug: "ana-boris", names: "Ana & Boris", date: "2027-06-12T16:00:00Z" };

  it("as the wedding's locale", () => {
    expect(toInvitationData({ ...base, locale: "fr-FR" } as never, celestial).locale).toBe("fr-FR");
  });

  it("English when the wedding has none", () => {
    expect(toInvitationData({ ...base } as never, celestial).locale).toBe("en-US");
  });
});
