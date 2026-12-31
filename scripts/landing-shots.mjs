/**
 * The home page's pictures of the invitations: each design on offer, opened
 * at a phone's size with the sample couple, saved to public/landing/inv-<id>.webp
 * (and its small one for the strip, thumb-<id>.webp), and with "wide" at a laptop's
 * size, saved to public/landing/wide-<id>.webp. As sharp as the designs' own art:
 * 1080 dots across on a phone, 2160 on a wide screen.
 *
 *   node scripts/landing-shots.mjs [http://localhost:5180] [wide] [id ...]
 *
 * Needs the site running locally and Chrome installed. Run it again after a
 * design's first screen changes.
 */
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { Buffer } from "node:buffer";
import process from "node:process";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { build } from "esbuild";
import { chromium } from "@playwright/test";

const args = process.argv.slice(2);
const base = args[0]?.startsWith("http") ? args.shift() : "http://localhost:5180";

const wide = args[0] === "wide" && !!args.shift();

const dir = join(tmpdir(), `landing-shots-${process.pid}`);
mkdirSync(dir, { recursive: true });
const out = join(dir, "designs.mjs");
await build({ entryPoints: ["src/lib/sampleInvitation.ts"], bundle: true, format: "esm", platform: "node", outfile: out, logLevel: "error" });
const { GALLERY, OPENS_ON_TAP, sampleInvitation } = await import(pathToFileURL(out).href);

const todo = GALLERY.filter((d) => !args.length || args.includes(d.id));
const browser = await chromium.launch({ channel: "chrome" });
let failed = 0;

async function shoot(design) {
  const context = await browser.newContext(wide ? { viewport: { width: 1440, height: 860 }, deviceScaleFactor: 1.5 } : { viewport: { width: 390, height: 844 }, deviceScaleFactor: 1080 / 390, isMobile: true, hasTouch: true });
  try {
    const page = await context.newPage();
    await page.addInitScript((v) => localStorage.setItem("luma.designPreview", v), JSON.stringify({ design: design.id, invitation: sampleInvitation(design) }));
    await page.goto(`${base}/designs/${design.id}/index.html?preview=1${OPENS_ON_TAP.has(design.id) ? "" : "&quiet=1"}`, { waitUntil: "load" });
    await page.waitForFunction(() => !document.documentElement.classList.contains("luma-loading"));
    await page.evaluate(() => document.fonts.ready);
    // until the first screen has settled: two looks the same, or 12 s for a design that never stops moving
    let last = "";
    for (let n = 0; n < 12; n++) {
      const now = (await page.screenshot({ type: "jpeg", quality: 40 })).toString("base64");
      if (n > 3 && now === last) break;
      last = now;
      await page.waitForTimeout(1000);
    }
    const shot = (await page.screenshot({ type: "png" })).toString("base64");
    // a page of our own does the packing: the design's may refuse pictures from elsewhere
    const packer = await context.newPage();
    const [big, thumb] = await packer.evaluate(async ([src, wide]) => {
      const im = new Image(); im.src = `data:image/png;base64,${src}`; await im.decode();
      const pack = (w, h, sh, q) => { const c = document.createElement("canvas"); c.width = w; c.height = h; const g = c.getContext("2d"); g.imageSmoothingQuality = "high"; g.drawImage(im, 0, 0, im.width, sh, 0, 0, w, h); return c.toDataURL("image/webp", q).split(",")[1]; };
      return [pack(im.width, im.height, im.height, 0.84), wide ? null : pack(192, 264, (im.width * 264) / 192, 0.86)];
    }, [shot, wide]);
    writeFileSync(`public/landing/${wide ? "wide" : "inv"}-${design.id}.webp`, Buffer.from(big, "base64"));
    if (thumb) writeFileSync(`public/landing/thumb-${design.id}.webp`, Buffer.from(thumb, "base64"));
    console.log("saved", design.id);
  } catch (e) {
    failed++;
    console.error("failed", design.id, e.message);
  } finally {
    await context.close();
  }
}

// three at a time: enough to be quick, few enough that each page animates properly
await Promise.all([0, 1, 2].map(async () => { while (todo.length) await shoot(todo.shift()); }));
await browser.close();
rmSync(dir, { recursive: true, force: true });
process.exit(failed ? 1 : 0);
