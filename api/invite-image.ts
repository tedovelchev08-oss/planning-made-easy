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
import { pngToJpeg } from "./_lib/pngToJpeg";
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

export async function drawPreview(w: OpenWedding, origin: string): Promise<Buffer | null> {
  const words = wordsFor(w);
  if (!words) return null;
  const look = lookFor(w.invitation?.template_id, w.plan);
  const files = fontFiles(look);
  const [fonts, bg] = await Promise.all([
    Promise.all(files.map(async (f) => ({ name: f.name, weight: f.weight as 300 | 400 | 500, style: f.style, data: await fromSite(origin, `/og/fonts/${f.file}.ttf`) }))),
    look.image ? fromSite(origin, `/og/bg/${look.image}.jpg`) : Promise.resolve(null),
  ]);
  const image = bg ? `data:image/jpeg;base64,${Buffer.from(bg).toString("base64")}` : undefined;
  const { ImageResponse } = await import("@vercel/og");
  const png = new ImageResponse(previewTree(look, words, image) as never, { width: 1200, height: 630, fonts });
  return pngToJpeg(Buffer.from(await png.arrayBuffer()));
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
      if (req.query.debug === "1") return res.status(500).send(String(e instanceof Error ? e.stack : e)); // TEMP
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
