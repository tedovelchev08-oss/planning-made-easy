// Records the screen side of Twofold's ad videos at 1080x1920 (9:16), from the
// running dev server (demo mode, `npm run dev` on :5199 or VITE_PORT).
//
//   node marketing/recordings/record.mjs [clip ...]
//
// Frames come from Chrome's screencast with their timestamps, then
// encode.swift turns each clip into an H.264 MP4 at 30 fps (macOS, no ffmpeg).
// Clips: chat_invite, invitation_open, chat_reply, rsvp_yes, planner_reply.
// Nothing here is sent anywhere: the reply clip swaps in a fake "sent" for the
// design's preview mode, only inside this recording.
import { chromium } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = join(HERE, "out");
const BASE = `http://localhost:${process.env.VITE_PORT ?? 5199}`;
const W = 360, H = 640, SCALE = 3;
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// the couple and the day, as the demo plan has them
const INVITATION = {
  partner1: "Maya", partner2: "Theo", hashtag: "#MayaAndTheo",
  date: "2027-08-11", time: "16:00",
  venueName: "The Glasshouse", venueAddress: "Hudson Yards, New York",
  dressCode: "Black tie", dressCodeNote: "", rsvpDeadline: "1 July 2027",
  story1: "", story2: "", music: { enabled: false, track: "" },
  gallery: [], schedule: [], faq: [], heroPhoto: "", rsvpOpen: true, isGuestView: true, registry: [],
};

async function screencast(page) {
  const cdp = await page.context().newCDPSession(page);
  const frames = [];
  cdp.on("Page.screencastFrame", async ({ data, metadata, sessionId }) => {
    frames.push({ data, t: metadata.timestamp });
    await cdp.send("Page.screencastFrameAck", { sessionId }).catch(() => {});
  });
  await cdp.send("Page.startScreencast", { format: "jpeg", quality: 92, maxWidth: W * SCALE, maxHeight: H * SCALE, everyNthFrame: 1 });
  return async () => {
    await cdp.send("Page.stopScreencast").catch(() => {});
    return frames;
  };
}

function save(name, frames, tailSec = 0.6) {
  const dir = join(OUT, "frames", name);
  rmSync(dir, { recursive: true, force: true });
  mkdirSync(dir, { recursive: true });
  const t0 = frames[0].t;
  const index = frames.map((f, i) => {
    const file = `${String(i).padStart(5, "0")}.jpg`;
    writeFileSync(join(dir, file), Buffer.from(f.data, "base64"));
    return { f: file, t: +(f.t - t0).toFixed(4) };
  });
  writeFileSync(join(dir, "times.json"), JSON.stringify({ frames: index, tail: tailSec }));
  const mp4 = join(OUT, `${name}.mp4`);
  execFileSync("swift", [join(HERE, "encode.swift"), dir, mp4, "30", String(W * SCALE), String(H * SCALE)], { stdio: "inherit" });
  console.log(`${name}: ${frames.length} frames, ${index.at(-1).t.toFixed(1)} s -> ${mp4}`);
}

async function newPage(browser) {
  const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: SCALE, isMobile: true, hasTouch: true, locale: "en-GB" });
  await ctx.addInitScript((inv) => {
    try {
      localStorage.setItem("luma.notice.cookies", "1");
      localStorage.setItem("luma.designPreview", JSON.stringify({ design: "celestial", invitation: inv }));
    } catch { /* ignore */ }
  }, INVITATION);
  return ctx.newPage();
}

const CELESTIAL = `${BASE}/designs/celestial/index.html?preview=1`;

// footage must not show the dev setup: the credit line's host, the demo badge
async function tidy(page) {
  await page.evaluate(() => {
    const scrub = () => {
      const credit = document.getElementById("tf-credit");
      if (credit && /localhost/i.test(credit.textContent)) credit.textContent = "Made with Twofold";
      document.querySelectorAll("button, span, div").forEach((el) => {
        if (el.children.length === 0 && /^Demo(, nothing is saved)?$/.test(el.textContent.trim())) {
          (el.closest("button, a, [role=button]") || el.parentElement || el).style.visibility = "hidden";
        }
      });
    };
    scrub();
    new MutationObserver(scrub).observe(document.body, { childList: true, subtree: true });
  });
}

async function untilDone(page, maxMs = 20000) {
  await page.waitForFunction(() => window.__done === true, null, { timeout: maxMs });
}

const clips = {
  // the still for the link preview card: Celestial's envelope with their names
  async thumb(browser) {
    const page = await newPage(browser);
    await page.goto(CELESTIAL);
    await wait(3500);
    mkdirSync(join(HERE, "assets"), { recursive: true });
    await page.screenshot({ path: join(HERE, "assets", "celestial-thumb.jpg"), type: "jpeg", quality: 90 });
    await page.context().close();
  },

  async chat_invite(browser) {
    const page = await newPage(browser);
    await page.goto(`${BASE}/marketing/recordings/chat.html?scene=invite&thumb=assets/celestial-thumb.jpg`);
    await page.waitForLoadState("load");
    const stop = await screencast(page);
    await untilDone(page);
    await wait(300);
    save("chat_invite", await stop());
    await page.context().close();
  },

  async invitation_open(browser) {
    const page = await newPage(browser);
    const stopP = page.goto(CELESTIAL);
    const stop = await screencast(page);
    await stopP;
    await tidy(page);
    await wait(2600);
    // the guest taps the rings (the envelope's tap target)
    await page.locator(".envelope-3d-scene").tap();
    await wait(5200);
    for (let i = 0; i < 6; i++) { await page.mouse.wheel(0, 120); await wait(260); }
    await wait(1400);
    save("invitation_open", await stop());
    await page.context().close();
  },

  async chat_reply(browser) {
    const page = await newPage(browser);
    await page.goto(`${BASE}/marketing/recordings/chat.html?scene=reply&thumb=assets/celestial-thumb.jpg`);
    await page.waitForLoadState("load");
    const stop = await screencast(page);
    await untilDone(page);
    await wait(300);
    save("chat_reply", await stop());
    await page.context().close();
  },

  async rsvp_yes(browser) {
    const page = await newPage(browser);
    // preview mode refuses to send; for this recording only, pretend it was sent
    await page.route("**/luma-bridge.js*", async (route) => {
      const res = await route.fetch();
      const body = (await res.text()).replace(
        /if \(preview\) return Promise\.resolve\(fail\([^)]*\)\);/,
        "if (preview) return new Promise(function (r) { setTimeout(function () { r(new Response('{}', { status: 200 })); }, 900); });",
      );
      await route.fulfill({ response: res, body });
    });
    await page.goto(CELESTIAL);
    // as the design intends: the form gives way to the thank-you (Celestial's own
    // .cel-form display currently overrides .hidden; tracked as a separate fix)
    await page.addStyleTag({ content: "#rsvp-form.hidden { display: none !important; }" });
    await wait(2600);
    await page.locator(".envelope-3d-scene").tap();
    await wait(4500);
    await tidy(page);
    await page.locator("#rsvp-name").scrollIntoViewIfNeeded();
    await page.evaluate(() => window.scrollBy(0, -60));
    await wait(800);
    const stop = await screencast(page);
    await wait(700);
    await page.locator("#rsvp-name").click();
    await page.locator("#rsvp-name").pressSequentially("Maria Petrova", { delay: 85 });
    await wait(500);
    await page.locator(".cel-send").scrollIntoViewIfNeeded();
    await wait(500);
    await page.locator(".cel-send").click();
    await wait(5200);
    save("rsvp_yes", await stop());
    await page.context().close();
  },

  async planner_reply(browser) {
    const page = await newPage(browser);
    await page.goto(`${BASE}/planner`);
    await wait(10500); // the demo plan boots
    // a guest answers on the demo invitation, so her reply is the newest one
    await page.goto(`${BASE}/invite`);
    await page.getByPlaceholder("As it appears on the invitation").fill("Maria Petrova");
    await page.getByRole("button", { name: "Joyfully accept" }).click();
    await page.getByRole("button", { name: /Send my answer/ }).click();
    await wait(1500);
    await tidy(page);
    // the demo plan lives only in memory: move inside the app, never reload
    await page.evaluate(() => {
      history.pushState({}, "", "/planner/invitation?tab=replies");
      dispatchEvent(new PopStateEvent("popstate"));
      scrollTo(0, 0);
    });
    await wait(700);
    const stop = await screencast(page);
    await wait(1500);
    // glide down to her answer, the newest in the list
    const row = page.getByText("Maria Petrova").first();
    const y = await row.evaluate((el) => el.getBoundingClientRect().top + window.scrollY - 180);
    await page.evaluate((top) => window.scrollTo({ top, behavior: "smooth" }), y);
    await wait(3600);
    save("planner_reply", await stop(), 2.2); // hold on her answer
    await page.context().close();
  },
};

const wanted = process.argv.slice(2);
const order = wanted.length ? wanted : ["thumb", "chat_invite", "invitation_open", "chat_reply", "rsvp_yes", "planner_reply"];
const browser = await chromium.launch();
try {
  for (const name of order) {
    if (!clips[name]) throw new Error(`no clip called ${name}`);
    await clips[name](browser);
  }
} finally {
  await browser.close();
}
