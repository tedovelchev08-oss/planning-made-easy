/**
 * GET /api/invite-image?slug=…&v=… — the picture a shared invitation link
 * shows (og:image), in the look of the couple's design. /invite points at it.
 *
 * Only an invitation the couple has opened to guests is drawn (the same
 * lookup as /invite, with the public anon key). Anything else is sent to the
 * plain Twofold picture. The guest's own name is never drawn: the address
 * names the wedding, not the guest.
 *
 * GET /api/invite-image?wedding=<id> with the couple's token draws their own
 * wedding, open or not: the planner's Share sheet shows it before they send.
 *
 * GET /api/invite-image?sample=<design>[&lang=fr] draws a made-up couple in
 * that design, for checking a design's picture.
 */
import type { VercelRequest, VercelResponse } from "@vercel/node";
import { openWedding, type OpenWedding } from "./invite-page";
import { readFileSync } from "node:fs";
import { join } from "node:path";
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

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/**
 * ?wedding=<id> with the couple's own token (Authorization: Bearer): their
 * wedding as saved, open to guests or not, so the planner can show the picture
 * before they send the link. Read with their token, so the database's own
 * rules decide (members only); anyone else gets nothing.
 */
async function ownWedding(req: VercelRequest): Promise<OpenWedding | null> {
  const id = typeof req.query.wedding === "string" && UUID.test(req.query.wedding) ? req.query.wedding : null;
  const auth = req.headers.authorization ?? "";
  const url = process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL;
  const anon = process.env.VITE_SUPABASE_ANON_KEY;
  if (!id || !auth.startsWith("Bearer ") || !url || !anon) return null;
  try {
    const r = await fetch(
      `${url.replace(/\/$/, "")}/rest/v1/weddings?id=eq.${id}&select=slug,names,partner_a,partner_b,date,venue,location,locale,plan,invitation_config(template_id)`,
      { headers: { apikey: anon, Authorization: auth }, signal: AbortSignal.timeout(2500) },
    );
    if (!r.ok) return null;
    const row = ((await r.json()) as Record<string, unknown>[])[0];
    if (!row) return null;
    const inv = row.invitation_config as { template_id?: string } | { template_id?: string }[] | null;
    const s = (k: string) => (typeof row[k] === "string" ? (row[k] as string) : null);
    return {
      slug: s("slug") ?? undefined, names: s("names"), partnerA: s("partner_a"), partnerB: s("partner_b"), date: s("date"),
      venue: s("venue"), location: s("location"), locale: s("locale"), plan: s("plan"),
      invitation: { template_id: (Array.isArray(inv) ? inv[0] : inv)?.template_id ?? null },
    };
  } catch {
    return null;
  }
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
// require exists on Vercel (CommonJS); the local dev server loads this file as an ES module, without it
const resvgWasm = () =>
  typeof require === "function" ? require.resolve("@resvg/resvg-wasm/index_bg.wasm") : join(process.cwd(), "node_modules/@resvg/resvg-wasm/index_bg.wasm");
const startResvg = () => (resvgReady ??= initWasm(readFileSync(resvgWasm())).catch((e) => {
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

  const own = typeof req.query.wedding === "string";
  const wedding = own ? await ownWedding(req) : sample(req.query) ?? (await openWedding(req.query));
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
    // the planner asked for its own wedding: say no, don't hand it our advert
    return own ? res.status(404).send("") : res.redirect(302, "/brand/og-image.png");
  }
  if (own) {
    res.setHeader("Cache-Control", "private, no-store");
    res.setHeader("Content-Type", "image/jpeg");
    return res.status(200).send(jpeg);
  }
  // the address changes with what's drawn (?v=); the couple can still close the invitation, so not for long
  res.setHeader("Cache-Control", "public, max-age=300, s-maxage=600, stale-while-revalidate=3600");
  res.setHeader("Content-Type", "image/jpeg");
  return res.status(200).send(jpeg);
}
