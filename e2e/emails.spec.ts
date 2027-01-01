import { test, expect } from "@playwright/test";

/**
 * The two emails Supabase sends for us (supabase/templates), as a real (local)
 * Supabase sends them: in the language chosen at sign-up, with links that work.
 * They are read from the local stack's mailbox, so nothing leaves the machine.
 */
const SUPABASE_URL = process.env.VITE_SUPABASE_URL ?? "";
const ANON_KEY = process.env.VITE_SUPABASE_ANON_KEY ?? "";
const MAILBOX = "http://127.0.0.1:54324";
const password = "e2e-password-2027";

type Mail = { Subject: string; HTML: string };

async function auth(path: string, body: unknown) {
  if (!/^http:\/\/(127\.0\.0\.1|localhost):/.test(SUPABASE_URL)) throw new Error("e2e runs against a local Supabase only");
  const res = await fetch(`${SUPABASE_URL}/auth/v1${path}`, {
    method: "POST",
    headers: { apikey: ANON_KEY, "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`${path}: ${res.status} ${await res.text()}`);
}

/** the newest email to an address, once there are `count` of them */
async function mailTo(address: string, count: number): Promise<Mail> {
  let ids: string[] = [];
  await expect.poll(async () => {
    const res = await fetch(`${MAILBOX}/api/v1/search?query=${encodeURIComponent(`to:"${address}"`)}`);
    ids = ((await res.json()) as { messages: { ID: string }[] }).messages.map((m) => m.ID);
    return ids.length;
  }, { timeout: 20_000 }).toBe(count);
  return (await (await fetch(`${MAILBOX}/api/v1/message/${ids[0]}`)).json()) as Mail;
}

const linkIn = (mail: Mail) => mail.HTML.match(/href="([^"]+\/verify\?[^"]+)"/)![1].replace(/&amp;/g, "&");

const EXPECTED: [locale: string | undefined, lang: string, confirm: string, reset: string][] = [
  [undefined, "en", "Confirm your email to begin your plan", "Choose a new password for Twofold"],
  ["en-US", "en", "Confirm your email to begin your plan", "Choose a new password for Twofold"],
  ["fr-FR", "fr", "Confirmez votre e-mail pour commencer votre plan", "Choisissez un nouveau mot de passe pour Twofold"],
  ["es-ES", "es", "Confirma tu correo para empezar vuestro plan", "Elige una contraseña nueva para Twofold"],
  ["de-DE", "de", "Bestätigen Sie Ihre E-Mail-Adresse und beginnen Sie Ihren Plan", "Wählen Sie ein neues Passwort für Twofold"],
  ["it-IT", "it", "Conferma la tua email per iniziare il vostro piano", "Scegli una nuova password per Twofold"],
];

for (const [locale, lang, confirm, reset] of EXPECTED) {
  test(`the emails speak ${locale ?? "English when the account has no language"}`, async ({ request }) => {
    const email = `mail-${lang}-${locale ? "set" : "none"}-${Date.now()}@example.com`;
    await auth("/signup", { email, password, data: locale ? { locale } : {} });
    const first = await mailTo(email, 1);
    expect(first.Subject).toBe(confirm);
    expect(first.HTML).toContain(`<html lang="${lang}">`);
    expect(first.HTML).not.toMatch(/\{\{|ZgotmplZ/); // what Go writes where it refuses an address
    expect(first.HTML).toContain('src="http://localhost:3000/mail/letter.jpg"');

    // the link confirms the address
    const res = await request.get(linkIn(first), { maxRedirects: 0 });
    expect(res.headers().location).toContain("access_token=");

    await new Promise((r) => setTimeout(r, 1500)); // one email a second per person
    await auth("/recover", { email });
    const second = await mailTo(email, 2);
    expect(second.Subject).toBe(reset);
    expect(second.HTML).toContain(`<html lang="${lang}">`);
  });
}

test("a French couple signs up, and both links lead where they should", async ({ browser }) => {
  const context = await browser.newContext({ locale: "fr-FR", baseURL: "http://localhost:3000" });
  const page = await context.newPage();
  const email = `mail-browser-${Date.now()}@example.com`;
  await page.goto("/begin");
  await page.locator("#auth-a").fill("Anaïs");
  await page.locator("#auth-b").fill("Boris");
  await page.locator("#auth-email").fill(email);
  await page.locator("#auth-password").fill(password);
  await page.locator('form button[type="submit"]').click();

  const confirmation = await mailTo(email, 1);
  expect(confirmation.Subject).toBe("Confirmez votre e-mail pour commencer votre plan");
  await page.goto(linkIn(confirmation));
  await page.waitForURL(/\/planner/);
  await context.close();

  // the reset link, opened on another device
  await auth("/recover", { email });
  const other = await browser.newContext({ locale: "fr-FR", baseURL: "http://localhost:3000" });
  const phone = await other.newPage();
  await phone.goto(linkIn(await mailTo(email, 2)));
  await phone.waitForURL(/\/new-password/);
  await other.close();
});
