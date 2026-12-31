import { describe, it, expect } from "vitest";
import { existsSync, readdirSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { STUDIO_DESIGNS } from "../../api/_lib/studioDesigns";

/**
 * Block 18c: every design in the catalogue has a guest page, wired to Twofold
 * the same way, with nothing fetched from outside Twofold and no sample couple
 * or stock photo in its markup.
 */
const page = (id: string) => resolve(__dirname, `../../public/designs/${id}/index.html`);

describe.each(STUDIO_DESIGNS.map((d) => [d.id]))("public/designs/%s", (id) => {
  const html = existsSync(page(id)) ? readFileSync(page(id), "utf8") : "";

  it("exists", () => expect(html).not.toBe(""));

  // most designs run the shared engine; a few (Map) are standalone pages with their own renderer
  const engine = html.includes('src="../_shared/wedding-core.js');

  it("loads the bridge before whatever draws the page", () => {
    const bridge = html.indexOf('src="../_shared/luma-bridge.js');
    const drawer = engine ? html.indexOf('src="../_shared/wedding-core.js') : html.search(/src="(luma-[a-z]+|crossing)\.js/);
    expect(bridge).toBeGreaterThan(0);
    expect(drawer).toBeGreaterThan(bridge);
  });

  // a design's own ".x-form{display:grid}" beat the shared .hidden class, so the
  // form stayed under the thank-you on Celestial, Amalfi and Art Deco
  it("puts the form away once the guest has replied", () => {
    if (!html.includes('onsubmit="submitRSVP(event)"')) return; // other designs hide theirs with [hidden] or their own ending
    expect(html).toMatch(/_shared\/wedding-ui\.css\?v=\d+/);
    const shared = readFileSync(resolve(__dirname, "../../public/designs/_shared/wedding-ui.css"), "utf8");
    expect(shared).toMatch(/#rsvp-form\.hidden[^{}]*\{\s*display:\s*none/);
  });

  it("asks nothing of other hosts (only a credit link may point out)", () => {
    const refs = [...html.matchAll(/(?:src|href)="(https?:[^"]+)"/g)].map((m) => m[1]);
    expect(refs.filter((u) => u !== "https://www.freepik.com")).toEqual([]);
    expect(html).not.toMatch(/url\(\s*["']?https?:/);
  });

  it("starts empty and guest-only, with no stock photo or sample story", () => {
    if (engine) expect(html).toContain("isGuestView: true");
    expect(html).not.toMatch(/unsplash|pexels/i);
    expect(html).not.toMatch(/<p id="story-text-[12]"[^>]*>\s*[^<\s]/);
    expect(html).not.toContain('id="builder-bar"');
  });

  // the template's stock lines, which read as generated rather than written
  // the original kit's calendar link pointed at a Netlify function Twofold doesn't have
  it("never sends a guest to a Netlify calendar function", () => {
    const js = existsSync(resolve(__dirname, `../../public/designs/${id}/design.js`)) ? readFileSync(resolve(__dirname, `../../public/designs/${id}/design.js`), "utf8") : "";
    const branch = js.indexOf("/.netlify/functions/calendar");
    if (branch > -1) expect(js.slice(Math.max(0, branch - 700), branch)).toMatch(/window\.lumaBoot/);
  });

  it("carries none of the template's stock lines", () => {
    expect(html).not.toMatch(/Counting Down to Forever|The Celebration Schedule|Frequently Asked Questions|A Few Favorite Moments|Eleanor &(amp;)? James|Joyfully Accepts|Regretfully Declines|"We can't wait to celebrate with you\."|Warm in December/);
  });
});

/*
 * The page is hidden (html.luma-loading) until the couple's details load. An
 * opening that runs on its own clock must wait for that, or on a slow phone it
 * plays to nobody: guests of Liquid Gold never saw theirs.
 */
describe.each([["celestial"], ["mirror-palace"], ["cinema"], ["liquid-gold"], ["red-thread"], ["glasshouse"], ["orange-grove"], ["in-bloom"], ["all-in"], ["map"], ["palm-shadow"], ["palm-springs"], ["tide"], ["undersea"], ["starlight"], ["sunrise"], ["paradise"], ["passage"], ["wildflower"], ["rosewater"], ["aegean"], ["jackpot"], ["shore-dinner"], ["riviera"], ["amalfi"]])(
  "public/designs/%s: its timed opening",
  (id) => {
    const dir = resolve(__dirname, `../../public/designs/${id}`);
    // the page and whatever script draws it (design.js on the shared engine, luma-<name>.js otherwise);
    // a page on the shared kit opens through Kit.opening, which does the waiting
    const page = readdirSync(dir).filter((f) => f === "index.html" || /\.js$/.test(f)).map((f) => readFileSync(resolve(dir, f), "utf8")).join("\n");
    // the three gates open through _shared/gate.js, which asks the kit
    const own = page.includes("_shared/gate.js") && /\bG\.start\(/.test(page) ? page + readFileSync(resolve(dir, "../_shared/gate.js"), "utf8") : page;
    const code = own.includes("_shared/kit.js") && /\bK\.opening\(/.test(own) ? readFileSync(resolve(dir, "../_shared/kit.js"), "utf8") : own;

    it("starts only once guests can see the page", () => {
      expect(code).toMatch(/classList\.contains\(['"]luma-loading['"]\)|luma-loading [^{}]*\{\s*animation-play-state:\s*paused/);
    });
  },
);

/*
 * Designs with their own RSVP handler (patched for Twofold) must read the form
 * BEFORE disabling its fields: disabled fields are left out of FormData, so
 * the answer would arrive empty (it did, once, in Riviera's first patch).
 */
const HANDLERS = ["design.js", "page.js"];
const own = STUDIO_DESIGNS.flatMap((d) =>
  HANDLERS.filter((f) => {
    const js = resolve(__dirname, `../../public/designs/${d.id}/${f}`);
    return existsSync(js) && readFileSync(js, "utf8").includes("reply goes to /api/rsvp");
  }).map((f) => [d.id, f]),
);

describe.each(own)("public/designs/%s/%s: its own RSVP handler", (id, file) => {
  const js = readFileSync(resolve(__dirname, `../../public/designs/${id}/${file}`), "utf8");
  const block = js.slice(js.indexOf("reply goes to /api/rsvp"));

  it("reads the answers before disabling the fields", () => {
    const read = block.search(/new FormData\(\w+\)/);
    const disable = block.indexOf(".disabled = true");
    expect(read).toBeGreaterThan(0);
    expect(disable).toBeGreaterThan(read);
  });

  it("waits for the answer instead of confirming regardless", () => {
    expect(block).toMatch(/\.then\(function\s*\(res\)/);
    expect(block).toMatch(/res\.ok/);
  });
});
