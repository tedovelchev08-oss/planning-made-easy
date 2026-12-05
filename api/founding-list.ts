/**
 * POST /api/founding-list: ask to be told when you can pay, at the founding
 * price (migration 0024, docs/FOUNDER-FINDINGS.md section 10).
 *
 *   From /founding, a visitor:  { email, locale, weddingDate?, consent: true, turnstile }
 *   From the upgrade window, a signed-in couple: Authorization: Bearer <their token>,
 *     { plan, locale }; the address is their account's, never one in the body.
 *
 * Off unless VITE_FOUNDING_LIST is "1" (the same switch the app reads): the
 * list may only collect addresses once the privacy policy says so.
 *
 * The answer is the same whether the address was new or already there, so
 * the form can't be used to find out who is on the list.
 */
import type { VercelRequest, VercelResponse } from "@vercel/node";
import { createClient } from "@supabase/supabase-js";
import { clientIp, hashIp, verifyTurnstile } from "./rsvp";

/** joins per visitor (or account) per hour */
export const PER_HOUR = 5;

const EMAIL = /^[^\s@]{1,64}@[^\s@]{1,190}\.[^\s@]{2,}$/;
const LOCALE = /^[a-z]{2}(-[A-Z]{2})?$/;
const DAY = /^\d{4}-\d{2}-\d{2}$/;

export const foundingListOpen = (env: { VITE_FOUNDING_LIST?: string } = process.env) => env.VITE_FOUNDING_LIST === "1";

export interface Join { email: string | null; locale: string; weddingDate: string | null; plan: "celebration" | "luxe" | null; turnstile: string | null }

/** Shape-check the body; the database checks again. Returns an error message, or the input. */
export function parseJoin(body: unknown, signedIn: boolean): Join | string {
  if (!body || typeof body !== "object") return "Expected a JSON body";
  const b = body as Record<string, unknown>;
  const locale = typeof b.locale === "string" && LOCALE.test(b.locale) ? b.locale : "en-US";
  const plan = b.plan === "celebration" || b.plan === "luxe" ? b.plan : null;
  if (signedIn) {
    if (!plan) return "Which plan?";
    return { email: null, locale, weddingDate: null, plan, turnstile: null };
  }
  const email = typeof b.email === "string" ? b.email.trim() : "";
  if (!EMAIL.test(email) || email.length > 254) return "Please check the email address.";
  if (b.consent !== true) return "Please tick the box to say we may email you.";
  if (typeof b.turnstile !== "string" || !b.turnstile || b.turnstile.length > 2048) return "Please complete the check";
  let weddingDate: string | null = null;
  if (typeof b.weddingDate === "string" && b.weddingDate) {
    if (!DAY.test(b.weddingDate) || Number.isNaN(Date.parse(b.weddingDate))) return "Please check the wedding date.";
    weddingDate = b.weddingDate;
  }
  return { email, locale, weddingDate, plan, turnstile: b.turnstile };
}

export default async function handler(req: VercelRequest, res: VercelResponse) {
  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ error: "Method not allowed" });
  }
  if (!foundingListOpen()) return res.status(404).json({ error: "The founding list isn't open." });

  const url = process.env.SUPABASE_URL || process.env.VITE_SUPABASE_URL;
  const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
  const secret = process.env.TURNSTILE_SECRET_KEY;
  if (!url || !serviceKey || !secret) return res.status(500).json({ error: "The founding list isn't set up." });
  const admin = createClient(url, serviceKey, { auth: { persistSession: false, autoRefreshToken: false } });

  // a signed-in couple: the account's own address, verified from the token
  const auth = req.headers.authorization ?? "";
  const jwt = auth.startsWith("Bearer ") ? auth.slice(7) : null;
  let user: { id: string; email: string } | null = null;
  if (jwt) {
    try {
      const { data, error } = await admin.auth.getUser(jwt);
      if (error || !data.user?.email) return res.status(401).json({ error: "Please sign in again." });
      user = { id: data.user.id, email: data.user.email };
    } catch {
      return res.status(401).json({ error: "Please sign in again." });
    }
  }

  const input = parseJoin(req.body, !!user);
  if (typeof input === "string") return res.status(400).json({ error: input });

  const ip = clientIp(req);
  if (!user && !(await verifyTurnstile(secret, input.turnstile!, ip))) {
    return res.status(403).json({ error: "We couldn't confirm you're a person. Please try the check again." });
  }

  const { data: hits, error: rateErr } = await admin.rpc("api_rate_hit", { p_bucket: "founding", p_key: hashIp(user ? `u:${user.id}` : ip, serviceKey) });
  if (rateErr) {
    console.error("[founding] rate check failed:", rateErr.message);
    return res.status(500).json({ error: "Something went wrong. Please try again." });
  }
  if (typeof hits === "number" && hits > PER_HOUR) return res.status(429).json({ error: "That's a lot of tries. Please wait a little and try again." });

  const { error } = await admin.rpc("join_founding_list", {
    p_email: user ? user.email : input.email, p_locale: input.locale, p_wedding_date: input.weddingDate,
    p_plan: input.plan, p_user: user?.id ?? null, p_source: user ? "upgrade" : "page",
  });
  if (error) {
    console.error("[founding] join failed:", error.code, error.message);
    return res.status(error.code === "23514" ? 400 : 500).json({ error: error.code === "23514" ? "Please check the email address." : "Something went wrong. Please try again." });
  }
  return res.status(200).json({ ok: true, email: user ? user.email : undefined });
}
