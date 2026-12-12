/**
 * GET /api/invite-image?slug=…&v=… — the picture a shared invitation link
 * shows (og:image), in the look of the couple's design. /invite points at it.
 *
 * Only an invitation the couple has opened to guests is drawn (the same
 * lookup as /invite, with the public anon key). Anything else is sent to the
 * plain Twofold picture. The guest's own name is never drawn: the address
 * names the wedding, not the guest.
 *
 * GET /api/invite-image?sample=<design>[&lang=fr] draws a made-up couple in
 * that design, for the planner and for checking a design's picture.
 */
import type { VercelRequest, VercelResponse } from "@vercel/node";
import { openWedding, type OpenWedding } from "./invite-page";
import { readFileSync } from "node:fs";
import satori from "satori";
import { initWasm, Resvg } from "@resvg/resvg-wasm";
import { encode } from "jpeg-js";
import { CLASSIC, STUDIO_LOOKS, fontFiles, lookFor, previewTree, wordsFor } from "./_lib/previewImage";

const SAMPLE_LANG = /^(en|fr|de|es|it)$/;

/** a made-up couple, for ?sample= */
function sample(query: VercelRequest["query"]): OpenWedding | null {
  const design = typeof query.sample === "string" ? query.sample : "";
  const id = design in STUDIO_LOOKS ? `studio:${design}` : design in CLASSIC ? design : null;
  if (!id) return null;
  const lang = typeof query.lang === "string" && SAMPLE_LANG.test(query.lang) ? query.lang : "en";
  return { partnerA: "Alexandra", partnerB: "Theodore", date: "2027-06-12", venue: "Villa Aurora", location: "Como", locale: lang, plan: "luxe", invitation: { template_id: id } };
}

/** files from the site itself, kept between requests on a warm function */
const kept = new Map<string, Promise<ArrayBuffer>>();
function fromSite(origin: string, path: string): Promise<ArrayBuffer> {
  const key = `${origin}${path}`;
  let got = kept.get(key);
  if (!got) {
    got = fetch(key, { signal: AbortSignal.timeout(4000) }).then((r) => {
      if (!r.ok) throw new Error(`${path}: ${r.status}`);
      return r.arrayBuffer();
    });
    got.catch(() => kept.delete(key));
    kept.set(key, got);
  }
  return got;
}

/**
 * resvg's wasm, started once per warm function. Read through require.resolve
 * so Vercel's file tracing ships it (vercel.json lists it too).
 */
let resvgReady: Promise<void> | null = null;
const startResvg = () => (resvgReady ??= initWasm(readFileSync(require.resolve("@resvg/resvg-wasm/index_bg.wasm"))).catch((e) => {
  resvgReady = null;
  throw e;
}));

/**
 * The picture as a JPEG: Satori lays it out as SVG, resvg paints the pixels,
 * jpeg-js encodes them. A photo-backed PNG would be 0.4 to 1 MB, over what
 * WhatsApp shows (about 300 KB); this comes to 40 to 180 KB.
 */
export async function drawPreview(w: OpenWedding, origin: string): Promise<Buffer | null> {
  const words = wordsFor(w);
  if (!words) return null;
  const look = lookFor(w.invitation?.template_id, w.plan);
  const files = fontFiles(look);
  const [fonts, bg] = await Promise.all([
    Promise.all(files.map(async (f) => ({ name: f.name, weight: f.weight as 300 | 400 | 500, style: f.style, data: await fromSite(origin, `/og/fonts/${f.file}.ttf`) }))),
    look.image ? fromSite(origin, `/og/bg/${look.image}.jpg`) : Promise.resolve(null),
    startResvg(),
  ]);
  const image = bg ? `data:image/jpeg;base64,${Buffer.from(bg).toString("base64")}` : undefined;
  const svg = await satori(previewTree(look, words, image) as never, { width: 1200, height: 630, fonts });
  const painted = new Resvg(svg, { fitTo: { mode: "width", value: 1200 } }).render();
  const jpeg = encode({ data: painted.pixels, width: painted.width, height: painted.height }, 84).data;
  painted.free();
  return Buffer.from(jpeg);
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  const host = req.headers["x-forwarded-host"] ?? req.headers.host;
  const proto = req.headers["x-forwarded-proto"] ?? "https";
  const origin = `${proto}://${host}`;

  const wedding = sample(req.query) ?? (await openWedding(req.query));
  let jpeg: Buffer | null = null;
  if (wedding) {
    try {
      jpeg = await drawPreview(wedding, origin);
    } catch (e) {
      console.error("invite-image: could not draw", e instanceof Error ? e.message : e);
    }
  }
  if (!jpeg) {
    res.setHeader("Cache-Control", "no-store");
    return res.redirect(302, "/brand/og-image.png");
  }
  // the address changes with what's drawn (?v=); the couple can still close the invitation, so not for long
  res.setHeader("Cache-Control", "public, max-age=300, s-maxage=600, stale-while-revalidate=3600");
  res.setHeader("Content-Type", "image/jpeg");
  return res.status(200).send(jpeg);
}
