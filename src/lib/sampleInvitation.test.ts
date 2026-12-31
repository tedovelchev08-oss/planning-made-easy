import { describe, it, expect } from "vitest";
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import en from "./text/en";
import { loadLocale } from "./i18n";
import { MOODS, WALL_ORDER, moodOf } from "./designMoods";
import { GALLERY, sampleInvitation } from "./sampleInvitation";

/** the home page's gallery: every design on offer, each with its picture and its one line */
describe("the home page's designs", () => {
  it("offers no retired design", () => {
    expect(GALLERY.length).toBeGreaterThan(0);
    expect(GALLERY.filter((d) => d.retired)).toEqual([]);
  });

  it("has a picture and a line for every design (a new design needs public/landing/inv-<id>.webp and ld.shelf.<id>)", () => {
    const missing = GALLERY.flatMap((d) => [
      ...["inv", "wide", "thumb", "wall"].map((k) => `${k}-${d.id}.webp`).filter((f) => !existsSync(resolve(__dirname, `../../public/landing/${f}`))),
      en[`ld.shelf.${d.id}`] ? [] : [`ld.shelf.${d.id}`],
    ].flat());
    expect(missing).toEqual([]);
  });

  it("hangs every design on the planner's wall, under one of its moods", () => {
    expect([...WALL_ORDER].sort()).toEqual(GALLERY.map((d) => d.id).sort());
    expect(GALLERY.filter((d) => !MOODS.includes(moodOf(d.id)!)).map((d) => d.id)).toEqual([]);
  });

  it("fills a design with the visitor's names, or the sample couple's", () => {
    const d = GALLERY[0];
    expect(sampleInvitation(d)).toMatchObject({ partner1: "Ana", partner2: "Boris", locale: "en-GB" });
    expect(sampleInvitation(d, " Mia ", "Leo", "fr")).toMatchObject({ partner1: "Mia", partner2: "Leo", locale: "fr" });
  });

  it("shows every design a whole wedding, in the visitor's language", async () => {
    await loadLocale("fr-FR");
    for (const d of GALLERY) {
      const inv = sampleInvitation(d, "", "", "fr-FR") as { schedule: unknown[]; faq: unknown[]; registry: unknown[]; goodToKnow: { stays: unknown[] }; story1: string };
      expect(inv.schedule).toHaveLength(5);
      expect(inv.faq).toHaveLength(2);
      expect(inv.registry).toHaveLength(2);
      expect(inv.goodToKnow.stays).toHaveLength(1);
      expect(inv.story1).toMatch(/^Le dîner/);
      // a key with no line would show as the key itself
      expect(JSON.stringify(inv), d.id).not.toContain("sw.");
    }
  });
});
