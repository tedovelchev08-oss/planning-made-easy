/**
 * The home page's pictures of the planner: five pages of the demo wedding, on a
 * wide screen and on a phone, in every language: public/landing/plan/<lang>/<page>-<wide|phone>.webp
 *
 *   node scripts/plan-shots.mjs [http://localhost:5180] [en fr ...]
 *
 * Both are taken on small screens on purpose: they are shown smaller than life, and the
 * words must still be read.
 *
 * Needs the site running locally and Chrome installed. The demo is rewritten on
 * its way to the browser (language, euros, the sample couple's names), never in the code.
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { Buffer } from "node:buffer";
import process from "node:process";
import { chromium } from "@playwright/test";

const args = process.argv.slice(2);
const base = args[0]?.startsWith("http") ? args.shift() : "http://localhost:5180";
const LANGS = args.length ? args : ["en", "fr", "de", "es", "it"];
const PAGES = ["seating", "guests", "budget", "timeline", "vendors"];
const tag = { en: "en-GB", fr: "fr-FR", de: "de-DE", es: "es-ES", it: "it-IT" };
const browser = await chromium.launch({ channel: "chrome" });

async function shoot(lang, phone) {
  const context = await browser.newContext({ viewport: phone ? { width: 340, height: 693 } : { width: 1120, height: 708 }, deviceScaleFactor: phone ? 2.7 : 1.6, locale: tag[lang], isMobile: phone, hasTouch: phone, reducedMotion: "reduce" });
  await context.addInitScript(() => localStorage.setItem("luma.notice.cookies", "1"));
  const page = await context.newPage(), dir = `public/landing/plan/${lang}`;
  mkdirSync(dir, { recursive: true });
  await page.route(/\/src\/lib\/store\.tsx/, async (route) => { const r = await route.fetch(); await route.fulfill({ response: r, body: (await r.text()).replace("Maya & Theo", "Ana & Boris") }); });
  await page.route(/\/src\/lib\/data\.ts/, async (route) => {
    const r = await route.fetch();
    await route.fulfill({ response: r, body: (await r.text()).replaceAll('"en-US"', `"${tag[lang]}"`).replaceAll('"USD"', '"EUR"').replace(/\bMaya\b/g, "Ana").replace(/\bTheo\b(?! Quist)/g, "Boris") });
  });
  await page.goto(`${base}/demo`);
  const link = (p) => page.locator(`a[href$="/${p}"]`).first();
  await link("guests").waitFor({ state: "attached", timeout: 30000 });
  await page.waitForTimeout(2500);
  // notes that would cover the page, and the pill that says this is the demo
  await page.addStyleTag({ content: '[role="status"],[role="alert"],[aria-live]:not(main *){display:none!important}' });
  for (const p of PAGES) {
    await link(p).evaluate((a) => a.click());
    await page.waitForTimeout(1800);
    // one step back in the seating room, so several tables are in the picture
    if (p === "seating" && !phone) { await page.locator("main button:has(svg.lucide-minus)").first().evaluate((b) => b.click()); await page.waitForTimeout(400); }
    const shot = (await page.screenshot({ type: "png" })).toString("base64");
    // a phone also has its status bar, and the line you swipe up from
    const data = await page.evaluate(async ([src, phone]) => {
      const im = new Image(); im.src = `data:image/png;base64,${src}`; await im.decode();
      const k = im.width / 390, top = phone ? Math.round(53 * k) : 0, c = document.createElement("canvas"); c.width = im.width; c.height = im.height + top;
      const g = c.getContext("2d"); g.fillStyle = "#0f0e0d"; g.fillRect(0, 0, c.width, c.height); g.drawImage(im, 0, top);
      if (phone) {
        g.fillStyle = "#f7f2e8"; g.font = `600 ${16 * k}px "Segoe UI", system-ui, sans-serif`; g.textAlign = "center"; g.fillText("9:41", 62 * k, 37 * k);
        [4, 6.5, 9, 11.5].forEach((h, i) => g.fillRect((302 + i * 4.6) * k, (37 - h) * k, 3 * k, h * k));
        g.strokeStyle = "#f7f2e8"; g.lineWidth = 1.2 * k; g.beginPath(); g.roundRect(328 * k, 25.5 * k, 23 * k, 11.5 * k, 3.4 * k); g.stroke(); g.beginPath(); g.roundRect(330 * k, 27.5 * k, 17 * k, 7.5 * k, 1.8 * k); g.fill();
      }
      return c.toDataURL("image/webp", 0.82).split(",")[1];
    }, [shot, phone]);
    writeFileSync(`${dir}/${p}-${phone ? "phone" : "wide"}.webp`, Buffer.from(data, "base64"));
  }
  console.log("saved", lang, phone ? "phone" : "wide");
  await context.close();
}
const todo = LANGS.flatMap((l) => [[l, false], [l, true]]);
await Promise.all([0, 1, 2, 3].map(async () => { while (todo.length) { const [l, p] = todo.shift(); await shoot(l, p); } }));
await browser.close();
