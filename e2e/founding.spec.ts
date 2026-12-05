import { test, expect } from "@playwright/test";

/**
 * The founding list (/founding, api/founding-list.ts, migration 0024): a
 * visitor asks to be told when payments open. The address is only kept with
 * the tick; the row lands in the database, once per address. Screenshots of
 * the page are kept in test-results/ for a look at it on a phone.
 */
const SUPABASE_URL = process.env.VITE_SUPABASE_URL ?? "";
const SERVICE_KEY = process.env.SUPABASE_SERVICE_ROLE_KEY ?? "";

async function rows(email: string) {
  if (!/^http:\/\/(127\.0\.0\.1|localhost):/.test(SUPABASE_URL)) throw new Error("e2e runs against a local Supabase only");
  const res = await fetch(`${SUPABASE_URL}/rest/v1/founding_list?select=email,source,locale,wedding_date,consent_at&email=ilike.${encodeURIComponent(email)}`, {
    headers: { apikey: SERVICE_KEY, Authorization: `Bearer ${SERVICE_KEY}` },
  });
  return (await res.json()) as { email: string; source: string; locale: string; wedding_date: string | null; consent_at: string }[];
}

test("a visitor asks to be told when they can pay", async ({ page }) => {
  const email = `founding-${Date.now()}@example.com`;
  await page.goto("/founding");
  await expect(page.getByRole("heading", { name: "Founding couples" })).toBeVisible();
  await expect(page.getByText("Celebration")).toBeVisible();
  await page.screenshot({ path: "test-results/founding-page-phone.png", fullPage: true });

  await page.locator("#fl-email").fill(email);
  // no tick, no address kept
  await page.getByRole("button", { name: "Tell me when I can pay" }).click();
  await expect(page.getByRole("alert")).toHaveText("Tick the box first, so we may write to you.");
  expect(await rows(email)).toEqual([]);

  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Tell me when I can pay" }).click();
  await expect(page.getByRole("heading", { name: "You're on the list" })).toBeVisible();
  await page.screenshot({ path: "test-results/founding-done-phone.png" });
  const [row] = await rows(email);
  expect(row).toMatchObject({ email, source: "page", locale: "en-US", wedding_date: null });
  expect(row.consent_at).toBeTruthy();

  // again, in capitals: still one row
  await page.goto("/founding");
  await page.locator("#fl-email").fill(email.toUpperCase());
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Tell me when I can pay" }).click();
  await expect(page.getByRole("heading", { name: "You're on the list" })).toBeVisible();
  expect(await rows(email)).toHaveLength(1);
});

test("the list refuses without the tick, whatever the page does", async ({ request }) => {
  const res = await request.post("/api/founding-list", { data: { email: "no-tick@example.com", locale: "en-US", turnstile: "t" } });
  expect(res.status()).toBe(400);
  expect(await rows("no-tick@example.com")).toEqual([]);
});
