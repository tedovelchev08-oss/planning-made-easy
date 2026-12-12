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
import { createHash } from "node:crypto";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SLUG = /^[a-z0-9-]{1,80}$/;

export interface Preview { title: string; description: string; lang?: string }

/** Text that goes inside an HTML attribute or element: nothing can break out of it. */
export const escapeHtml = (s: string) =>
  s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");

/**
 * The preview's words in the wedding's language (its `locale`), spelled out by
 * hand: Intl's punctuation differs between Node versions ("Saturday, 12 June").
 * The guest page speaks to a guest the same way (German Sie, Spanish tú).
 */
const WORDS = {
  en: {
    days: ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
    months: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    date: (w: string, d: number, m: string, y: number) => `${w} ${d} ${m} ${y}`,
    title: (names: string) => `${names} are getting married`,
    invited: "You're invited: open the invitation to reply.",
  },
  fr: {
    days: ["dimanche", "lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi"],
    months: ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
    date: (w: string, d: number, m: string, y: number) => `${w} ${d} ${m} ${y}`,
    title: (names: string) => `${names} se marient`,
    invited: "Vous êtes parmi les invités : ouvrez l’invitation pour répondre.",
  },
  es: {
    days: ["domingo", "lunes", "martes", "miércoles", "jueves", "viernes", "sábado"],
    months: ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"],
    date: (w: string, d: number, m: string, y: number) => `${w} ${d} de ${m} de ${y}`,
    title: (names: string) => `${names} se casan`,
    invited: "Te esperamos: abre la invitación para responder.",
  },
  de: {
    days: ["Sonntag", "Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag"],
    months: ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    date: (w: string, d: number, m: string, y: number) => `${w}, ${d}. ${m} ${y}`,
    title: (names: string) => `${names} heiraten`,
    invited: "Sie sind eingeladen: Öffnen Sie die Einladung, um zu antworten.",
  },
  it: {
    days: ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"],
    months: ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
    date: (w: string, d: number, m: string, y: number) => `${w} ${d} ${m} ${y}`,
    title: (names: string) => `${names} si sposano`,
    invited: "Sei tra gli invitati: apri l’invito per rispondere.",
  },
} as const;
type Lang = keyof typeof WORDS;

/** "fr-CA" or "fr" reads French; a language we don't speak reads English. */
export const langOf = (locale: string | null | undefined): Lang => {
  const l = (locale ?? "").slice(0, 2).toLowerCase();
  return l in WORDS ? (l as Lang) : "en";
};

/** "Saturday 12 June 2027" (or the wedding's language), on the wedding's own calendar day. */
export function longDate(iso: string, lang: Lang = "en"): string | null {
  const day = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso ?? "");
  if (!day) return null;
  const d = new Date(Date.UTC(+day[1], +day[2] - 1, +day[3]));
  if (Number.isNaN(d.getTime())) return null;
  const w = WORDS[lang];
  return w.date(w.days[d.getUTCDay()], d.getUTCDate(), w.months[d.getUTCMonth()], d.getUTCFullYear());
}

/** What the preview says for an open invitation. */
export function previewFor(w: { names?: string | null; partnerA?: string | null; partnerB?: string | null; date?: string | null; venue?: string | null; location?: string | null; locale?: string | null }): Preview | null {
  const lang = langOf(w.locale);
  const say = WORDS[lang];
  const pair = [w.partnerA, w.partnerB].map((n) => (n ?? "").trim()).filter(Boolean);
  const names = (pair.length === 2 ? `${pair[0]} & ${pair[1]}` : (w.names ?? "").trim()).slice(0, 120);
  if (!names) return null;
  const when = w.date ? longDate(w.date, lang) : null;
  const where = [w.venue, w.location].map((s) => (s ?? "").trim()).filter(Boolean).join(", ").slice(0, 160);
  const details = [when, where].filter(Boolean).join(" · ");
  return {
    title: say.title(names),
    description: details ? `${details}. ${say.invited}` : say.invited,
    ...(lang === "en" ? {} : { lang }),
  };
}

/** index.html with the preview written into it. Every replaced tag must already be there. */
export function withPreview(html: string, p: Preview, url: string, image?: string | null): string {
  const t = escapeHtml(p.title), d = escapeHtml(p.description), u = escapeHtml(url);
  const out = image ? html.replace(/(<meta\s+property="og:image"\s+content=")[^"]*(")/, `$1${escapeHtml(image)}$2`) : html;
  return out
    .replace(/<html lang="[^"]*"/, `<html lang="${p.lang ?? "en"}"`)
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

/** What get_public_wedding says about an open invitation (the fields used here). */
export type OpenWedding = Parameters<typeof previewFor>[0] & { slug?: string; live?: boolean; plan?: string | null; invitation?: { template_id?: string | null } | null };

/** The open invitation a link points at, or null for anything else. Never throws. */
export async function openWedding(query: VercelRequest["query"]): Promise<OpenWedding | null> {
  const url = process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL;
  const anon = process.env.VITE_SUPABASE_ANON_KEY;
  if (!url || !anon) return null;
  const token = typeof query.token === "string" && UUID.test(query.token) ? query.token : null;
  let slug = typeof query.slug === "string" && SLUG.test(query.slug) ? query.slug : null;
  try {
    if (token) slug = (await rpc<{ slug: string }>(url, anon, "get_guest_by_token", { p_token: token }))?.slug ?? null;
    if (!slug) return null;
    const pub = await rpc<OpenWedding>(url, anon, "get_public_wedding", { p_slug: slug });
    if (!pub || pub.live === false) return null;
    return { ...pub, slug: pub.slug ?? slug };
  } catch {
    return null;
  }
}

/**
 * The link picture's address: by the wedding's slug, never the guest's token
 * (one picture per wedding, and nothing personal in it), with a short hash of
 * everything drawn so a chat app that keeps pictures by address fetches a new
 * one when the couple changes a name, the date or the design.
 */
export function imageUrl(origin: string, w: OpenWedding): string | null {
  if (!w.slug || !SLUG.test(w.slug)) return null;
  const drawn = [w.names, w.partnerA, w.partnerB, w.date, w.venue, w.location, w.locale, w.plan, w.invitation?.template_id].map((v) => v ?? "").join("|");
  const v = createHash("sha256").update(drawn).digest("hex").slice(0, 10);
  return `${origin}/api/invite-image?slug=${w.slug}&v=${v}`;
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  const search = (req.url ?? "").includes("?") ? (req.url ?? "").slice((req.url ?? "").indexOf("?")) : "";
  const host = req.headers["x-forwarded-host"] ?? req.headers.host;
  const proto = req.headers["x-forwarded-proto"] ?? "https";

  const [page, wedding] = await Promise.all([
    fetch(`${proto}://${host}/index.html`, { signal: AbortSignal.timeout(2500) })
      .then((r) => (r.ok ? r.text() : null))
      .catch(() => null),
    openWedding(req.query),
  ]);

  if (!page) {
    res.setHeader("Cache-Control", "no-store");
    return res.redirect(307, `/#/invite${search}`);
  }

  // per link, and the couple can close it at any time: a minute at the edge, no longer
  res.setHeader("Cache-Control", "public, max-age=0, s-maxage=60, stale-while-revalidate=300");
  res.setHeader("Content-Type", "text/html; charset=utf-8");
  const preview = wedding ? previewFor(wedding) : null;
  const origin = `${proto}://${host}`;
  return res.status(200).send(preview && wedding ? withPreview(page, preview, `${origin}/invite${search}`, imageUrl(origin, wedding)) : page);
}
