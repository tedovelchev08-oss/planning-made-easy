import { describe, it, expect } from "vitest";
import { existsSync } from "node:fs";
import { resolve } from "node:path";
import en from "./text/en";
import { GALLERY, sampleInvitation } from "./sampleInvitation";

/** the home page's gallery: every design on offer, each with its picture and its one line */
describe("the home page's designs", () => {
  it("offers no retired design", () => {
    expect(GALLERY.length).toBeGreaterThan(0);
    expect(GALLERY.filter((d) => d.retired)).toEqual([]);
  });

  it("has a picture and a line for every design (a new design needs public/landing/inv-<id>.jpg and ld.shelf.<id>)", () => {
    const missing = GALLERY.flatMap((d) => [
      existsSync(resolve(__dirname, `../../public/landing/inv-${d.id}.jpg`)) ? [] : [`inv-${d.id}.jpg`],
      en[`ld.shelf.${d.id}`] ? [] : [`ld.shelf.${d.id}`],
    ].flat());
    expect(missing).toEqual([]);
  });

  it("fills a design with the visitor's names, or the sample couple's", () => {
    const d = GALLERY[0];
    expect(sampleInvitation(d)).toMatchObject({ partner1: "Ana", partner2: "Boris", locale: "en-GB" });
    expect(sampleInvitation(d, " Mia ", "Leo", "fr")).toMatchObject({ partner1: "Mia", partner2: "Leo", locale: "fr" });
  });
});
