import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { STUDIO_DESIGNS } from "../../api/_lib/studioDesigns";

/** How many are coming is answered by tapping the design's own things (tiles, cards, tickets), never by a plus and a minus (owner, 2026-12-28) */
describe("replies without plus and minus", () => {
  for (const id of ["amalfi", "all-in", "cinema", "celestial", "riviera", "undersea", "shore-dinner", "starlight", "sunrise", "paradise", "passage", "wildflower", "rosewater", "aegean", "jackpot"]) {
    it(id, () => {
      expect(STUDIO_DESIGNS.some((d) => d.id === id)).toBe(true);
      const html = readFileSync(`public/designs/${id}/index.html`, "utf8");
      const form = html.slice(html.indexOf('id="rsvp-form"'), html.indexOf("</form>"));
      expect(form).not.toMatch(/<button[^>]*>\s*(\+|−|&minus;|-)\s*<\/button>/);
    });
  }
});
