/**
 * GET /invite?slug=… | ?token=… — the guest page, with the couple's names in
 * the link preview.
 *
 * A link pasted into WhatsApp, iMessage or an email shows a preview built from
 * the page's <head>, read by a server that runs no JavaScript. The app's own
 * head says "Twofold — Two of you. One plan." for every page, so every
 * invitation arrived as an advert for us. This function serves the same
 * index.html with the title and description rewritten for the couple:
 * "Ana & Boris are getting married", the date and the place.
 *
 * Only an invitation the couple has opened to guests gets their names
 * (get_public_wedding with the public anon key, so the same rules apply as on
 * the page itself). A closed, missing or malformed link gets the plain head.
 * The guest's own name is never put in the preview: a forwarded link would
 * show it to someone else.
 *
 * If index.html can't be read, the browser is sent to /#/invite?…: the app
 * loads from the plain index and rewrites the address back (legacyHash.ts),
 * so the guest still gets the invitation, only without the preview.
 */
import type { VercelRequest, VercelResponse } from "@vercel/node";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SLUG = /^[a-z0-9-]{1,80}$/;

export interface Preview { title: string; description: string }

/** Text that goes inside an HTML attribute or element: nothing can break out of it. */
export const escapeHtml = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");

const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

/** "Saturday 12 June 2027", in English, on the wedding's own calendar day. */
export function longDate(iso: string): string | null {
  const day = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso ?? "");
  if (!day) return null;
  const d = new Date(Date.UTC(+day[1], +day[2] - 1, +day[3]));
  if (Number.isNaN(d.getTime())) return null;
  // spelled out by hand: Intl's punctuation differs between Node versions ("Saturday, 12 June")
  return `${DAYS[d.getUTCDay()]} ${d.getUTCDate()} ${MONTHS[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
}

/** What the preview says for an open invitation. */
export function previewFor(w: { names?: string | null; partnerA?: string | null; partnerB?: string | null; date?: string | null; venue?: string | null; location?: string | null }): Preview | null {
  const pair = [w.partnerA, w.partnerB].map((n) => (n ?? "").trim()).filter(Boolean);
  const names = (pair.length === 2 ? `${pair[0]} & ${pair[1]}` : (w.names ?? "").trim()).slice(0, 120);
  if (!names) return null;
  const when = w.date ? longDate(w.date) : null;
  const where = [w.venue, w.location].map((s) => (s ?? "").trim()).filter(Boolean).join(", ").slice(0, 160);
  const details = [when, where].filter(Boolean).join(" · ");
  return {
    title: `${names} are getting married`,
    description: details ? `${details}. You're invited: open the invitation to reply.` : "You're invited: open the invitation to reply.",
  };
}

/** index.html with the preview written into it. Every replaced tag must already be there. */
export function withPreview(html: string, p: Preview, url: string): string {
  const t = escapeHtml(p.title), d = escapeHtml(p.description), u = escapeHtml(url);
  return html
    .replace(/<title>[\s\S]*?<\/title>/, `<title>${t}</title>`)
    .replace(/(<meta\s+name="description"\s+content=")[^"]*(")/, `$1${d}$2`)
    .replace(/(<meta\s+property="og:title"\s+content=")[^"]*(")/, `$1${t}$2`)
    .replace(/(<meta\s+property="og:description"\s+content=")[^"]*(")/, `$1${d}$2`)
    .replace(/(<meta\s+property="og:url"\s+content=")[^"]*(")/, `$1${u}$2`);
}

async function rpc<T>(url: string, key: string, fn: string, args: Record<string, unknown>): Promise<T | null> {
  const res = await fetch(`${url.replace(/\/$/, "")}/rest/v1/rpc/${fn}`, {
    method: "POST",
    headers: { apikey: key, Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify(args),
    signal: AbortSignal.timeout(2500),
  });
  if (!res.ok) throw new Error(`${fn} failed: ${res.status}`);
  return (await res.json()) as T | null;
}

/** The couple's preview, or null for anything that isn't an open invitation. Never throws. */
async function lookup(query: VercelRequest["query"]): Promise<Preview | null> {
  const url = process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL;
  const anon = process.env.VITE_SUPABASE_ANON_KEY;
  if (!url || !anon) return null;
  const token = typeof query.token === "string" && UUID.test(query.token) ? query.token : null;
  let slug = typeof query.slug === "string" && SLUG.test(query.slug) ? query.slug : null;
  try {
    if (token) slug = (await rpc<{ slug: string }>(url, anon, "get_guest_by_token", { p_token: token }))?.slug ?? null;
    if (!slug) return null;
    const pub = await rpc<Parameters<typeof previewFor>[0] & { live?: boolean }>(url, anon, "get_public_wedding", { p_slug: slug });
    if (!pub || pub.live === false) return null;
    return previewFor(pub);
  } catch {
    return null;
  }
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  const search = (req.url ?? "").includes("?") ? (req.url ?? "").slice((req.url ?? "").indexOf("?")) : "";
  const host = req.headers["x-forwarded-host"] ?? req.headers.host;
  const proto = req.headers["x-forwarded-proto"] ?? "https";

  const [page, preview] = await Promise.all([
    fetch(`${proto}://${host}/index.html`, { signal: AbortSignal.timeout(2500) })
      .then((r) => (r.ok ? r.text() : null))
      .catch(() => null),
    lookup(req.query),
  ]);

  if (!page) {
    res.setHeader("Cache-Control", "no-store");
    return res.redirect(307, `/#/invite${search}`);
  }

  // per link, and the couple can close it at any time: a minute at the edge, no longer
  res.setHeader("Cache-Control", "public, max-age=0, s-maxage=60, stale-while-revalidate=300");
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  return res.status(200).send(preview ? withPreview(page, preview, `${proto}://${host}/invite${search}`) : page);
}
