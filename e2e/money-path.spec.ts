import { test, expect, type Page } from "@playwright/test";

/**
 * The path a paying couple and their guests walk, in a real browser against a
 * real (local) Supabase and the real /api functions:
 *
 *   sign up → set up the wedding → add a guest → open the invitation to
 *   guests → a guest opens the link and says yes → the couple sees the reply →
 *   the partner opens the plan and each sees which page the other is on
 *
 * The purchase step runs only when a Stripe TEST key is configured
 * (STRIPE_SECRET_KEY starting sk_test_); it stops at Stripe's checkout page,
 * which is where our code hands over.
 */
const SUPABASE_URL = process.env.VITE_SUPABASE_URL ?? "";
const SERVICE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY ?? "";

/** Read the database as the service role. Local Supabase only: never point this at production. */
async function admin<T>(path: string, init: RequestInit = {}): Promise<T> {
  if (!/^http:\/\/(127\.0\.0\.1|localhost):/.test(SUPABASE_URL)) throw new Error("e2e runs against a local Supabase only");
  const res = await fetch(`${SUPABASE_URL}${path}`, {
    ...init,
    headers: { apikey: SERVICE_KEY, Authorization: `Bearer ${SERVICE_KEY}`, "Content-Type": "application/json", ...(init.headers ?? {}) },
  });
  if (!res.ok) throw new Error(`${path}: ${res.status} ${await res.text()}`);
  const text = await res.text();
  return (text ? JSON.parse(text) : null) as T;
}

/** Closes whatever greets a first visit (the cookie note, the invitation walk-through). */
async function dismissGreetings(page: Page) {
  for (const name of ["Got it", "Close the walk-through"]) {
    const b = page.getByRole("button", { name });
    if (await b.isVisible().catch(() => false)) await b.click();
  }
}

test("a couple signs up, invites a guest, and sees the guest's yes", async ({ page, browser }) => {
  const email = `e2e-${Date.now()}@example.com`;
  const password = "e2e-password-2027";

  // 1. sign up
  await page.goto("/begin");
  await page.locator("#auth-a").fill("Ana");
  await page.locator("#auth-b").fill("Boris");
  await page.locator("#auth-email").fill(email);
  await page.locator("#auth-password").fill(password);
  await page.getByRole("button", { name: "Begin our plan" }).click();

  // local Supabase may ask for email confirmation: confirm as the admin and sign in
  const inbox = page.getByRole("heading", { name: "Check your inbox" });
  const setup = page.getByRole("dialog", { name: "Set up your wedding" });
  await expect(inbox.or(setup)).toBeVisible();
  if (await inbox.isVisible()) {
    const { users } = await admin<{ users: { id: string; email: string }[] }>("/auth/v1/admin/users?per_page=200");
    const user = users.find((u) => u.email === email)!;
    await admin(`/auth/v1/admin/users/${user.id}`, { method: "PUT", body: JSON.stringify({ email_confirm: true }) });
    await page.goto("/sign-in");
    await page.locator("#auth-email").fill(email);
    await page.locator("#auth-password").fill(password);
    await page.getByRole("button", { name: "Sign in" }).click();
  }

  // 2. set up the wedding (names come from sign-up)
  await expect(setup).toBeVisible();
  await expect(setup.getByPlaceholder("Maya & Theo")).toHaveValue("Ana & Boris");
  const nextYear = new Date().getFullYear() + 1;
  await setup.locator('input[type="date"]').fill(`${nextYear}-06-12`);
  await setup.getByPlaceholder("The Glasshouse, New York").fill("Villa Lago, Lake Como");
  await setup.locator('button[type="submit"]').click();
  await expect(setup).toBeHidden();
  await dismissGreetings(page);

  // 3. add a guest
  await page.goto("/planner/guests");
  await dismissGreetings(page);
  await page.getByRole("button", { name: "Add a guest" }).first().click();
  await page.getByPlaceholder("Ava Andersson").fill("Priya Shah");
  await page.getByRole("button", { name: "Add guest" }).click();
  await expect(page.getByText("Priya Shah").first()).toBeVisible();

  // 4. open the invitation to guests
  await page.goto("/planner/invitation");
  await dismissGreetings(page);
  await page.getByRole("button", { name: "Share" }).first().click();
  const open = page.getByRole("switch", { name: /Open to guests/ });
  await expect(open).toHaveAttribute("aria-checked", "false");
  await open.click();
  await expect(open).toHaveAttribute("aria-checked", "true");

  // the edits reach the database (the save queue flushes within a second or two)
  const { users } = await admin<{ users: { id: string; email: string }[] }>("/auth/v1/admin/users?per_page=200");
  const ownerId = users.find((u) => u.email === email)!.id;
  let wedding = { id: "", slug: "" };
  await expect
    .poll(async () => {
      wedding = (await admin<{ id: string; slug: string }[]>(`/rest/v1/weddings?select=id,slug&owner_id=eq.${ownerId}`))[0] ?? wedding;
      return wedding.slug;
    }, { timeout: 20_000 })
    .not.toBe("");
  await expect
    .poll(async () => (await admin<{ is_live: boolean }[]>(`/rest/v1/invitation_config?select=is_live&wedding_id=eq.${wedding.id}`))[0]?.is_live, { timeout: 20_000 })
    .toBe(true);

  // 5. a guest, on their own phone, opens the link and says yes
  const guestContext = await browser.newContext();
  const guest = await guestContext.newPage();
  await guest.goto(`/invite?slug=${wedding.slug}&src=whatsapp`);
  await dismissGreetings(guest);
  // a new wedding starts on The Red Thread, and every guest is sent on to it
  await guest.waitForURL(/\/designs\/red-thread\//);
  await expect(guest.locator("html")).not.toHaveClass(/luma-loading/, { timeout: 20_000 });
  await guest.getByLabel("Your Name").fill("Priya Shah");
  await expect(guest.getByLabel("A note for us")).toBeHidden(); // notes are part of Celebration
  await guest.getByText("Yes", { exact: true }).click();
  await guest.getByRole("button", { name: "Send our reply" }).click();
  await expect(guest.locator("#rsvp-confirmed")).toBeVisible({ timeout: 20_000 });
  await guestContext.close();

  // 6. the couple sees the reply
  await expect
    .poll(async () => (await admin<{ name: string; answer: string }[]>(`/rest/v1/rsvps?select=name,answer&wedding_id=eq.${wedding.id}`)).map((r) => `${r.name}:${r.answer}`), { timeout: 20_000 })
    .toContain("Priya Shah:yes");
  await page.goto("/planner/invitation?tab=replies");
  await dismissGreetings(page);
  await expect(page.getByText("Priya Shah").first()).toBeVisible();

  // adding it to the guest list is saved, so it doesn't come back as new
  await page.getByRole("button", { name: "Add to the list" }).click();
  await expect
    .poll(async () => (await admin<{ synced: boolean }[]>(`/rest/v1/rsvps?select=synced&wedding_id=eq.${wedding.id}`)).map((r) => r.synced), { timeout: 20_000 })
    .toEqual([true]);

  // the owner invites their partner, mistyping the address first, and takes that one back
  const pending = async () => (await admin<{ email: string }[]>(`/rest/v1/wedding_invites?select=email&wedding_id=eq.${wedding.id}`)).map((i) => i.email).sort();
  await page.getByRole("button", { name: "Account menu" }).click();
  await page.getByLabel("Partner email address").fill("bors@example.com");
  await page.getByRole("button", { name: "Invite", exact: true }).click();
  await expect(page.getByRole("link", { name: "Send on WhatsApp" })).toHaveAttribute("href", /bors%40example\.com/);
  await page.getByRole("button", { name: "Invite another address" }).click();
  await page.getByLabel("Partner email address").fill("boris@example.com");
  await page.getByRole("button", { name: "Invite", exact: true }).click();
  await expect(page.getByRole("link", { name: "Send on WhatsApp" })).toHaveAttribute("href", /boris%40example\.com/);
  expect(await pending()).toEqual(["boris@example.com", "bors@example.com"]);
  await page.getByRole("button", { name: "Remove the invite for bors@example.com" }).click();
  await expect(page.getByText("bors@example.com", { exact: true })).toBeHidden();
  expect(await pending()).toEqual(["boris@example.com"]);

  // 7. the partner opens the plan on their own phone: each sees where the other is
  const partnerEmail = `e2e-partner-${Date.now()}@example.com`;
  const partner = await admin<{ id: string }>("/auth/v1/admin/users", {
    method: "POST",
    body: JSON.stringify({ email: partnerEmail, password, email_confirm: true, user_metadata: { partner_a: "Boris" } }),
  });
  await admin("/rest/v1/wedding_members", {
    method: "POST", headers: { Prefer: "return=minimal" },
    body: JSON.stringify({ wedding_id: wedding.id, user_id: partner.id, role: "partner" }),
  });
  const partnerContext = await browser.newContext();
  const partnerPage = await partnerContext.newPage();
  await partnerPage.goto("/sign-in");
  await partnerPage.locator("#auth-email").fill(partnerEmail);
  await partnerPage.locator("#auth-password").fill(password);
  await partnerPage.getByRole("button", { name: "Sign in" }).click();
  await partnerPage.waitForURL(/\/planner/);
  await partnerPage.goto("/planner/seating");
  await page.goto("/planner/guests");
  await expect(page.getByRole("status").filter({ hasText: "Boris is on Seating" })).toBeVisible({ timeout: 20_000 });
  await expect(partnerPage.getByRole("status").filter({ hasText: /Ana is on Guests/ })).toBeVisible({ timeout: 20_000 });
  await partnerContext.close();
  await expect(page.getByRole("status").filter({ hasText: "Boris is" })).toBeHidden({ timeout: 20_000 });

  // 8. before payments open, choosing a plan asks to be told instead (the founding list)
  if (process.env.VITE_FOUNDING_LIST === "1") {
    await page.goto("/");
    await dismissGreetings(page);
    // on a phone the plans are three doors, and Luxe stands open first
    await page.getByRole("button", { name: /^Celebration/ }).click();
    await page.getByRole("button", { name: "Choose Celebration" }).click();
    const window = page.getByRole("dialog", { name: "Checkout" });
    await expect(window.getByText(/^Founding price, then/)).toBeVisible();
    // no promise of a Stripe checkout while nothing can be paid
    await expect(window.getByText("Founding price · payments open soon")).toBeVisible();
    await expect(window.getByText("Secure checkout · Stripe")).toHaveCount(0);
    await window.getByRole("button", { name: "Tell me when I can pay" }).click();
    await expect(window.getByRole("status")).toContainText(`We'll write to ${email} once`);
    await page.screenshot({ path: "test-results/founding-upgrade-phone.png" });
    const [row] = await admin<{ plan_wanted: string; source: string; user_id: string | null }[]>(`/rest/v1/founding_list?select=plan_wanted,source,user_id&email=eq.${encodeURIComponent(email)}`);
    expect(row).toMatchObject({ plan_wanted: "celebration", source: "upgrade" });
    expect(row.user_id).toBeTruthy();
  }

  // 9. paying: only with a Stripe test key, only while payments are open, and only as far as Stripe's own page
  if ((process.env.STRIPE_SECRET_KEY ?? "").startsWith("sk_test_") && process.env.VITE_FOUNDING_LIST !== "1") {
    const res = await page.evaluate(async (wid) => {
      const raw = Object.entries(localStorage).find(([k]) => k.startsWith("sb-") && k.endsWith("-auth-token"))?.[1];
      const jwt = raw ? (JSON.parse(raw) as { access_token: string }).access_token : "";
      const r = await fetch("/api/create-checkout", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: `Bearer ${jwt}` },
        body: JSON.stringify({ tier: "celebration", wedding_id: wid, currency: "eur" }),
      });
      return { status: r.status, body: (await r.json()) as { url?: string } };
    }, wedding.id);
    expect(res.status).toBe(200);
    expect(res.body.url).toMatch(/^https:\/\/checkout\.stripe\.com\//);
  }
});
