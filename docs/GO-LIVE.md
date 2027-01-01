# Luma: go-live checklist

Everything between "the code is ready" and "real couples can pay". Work top to bottom: later steps
assume earlier ones. Each step says **where**, **what**, and **how to check it worked**.
[ENVIRONMENTS.md](ENVIRONMENTS.md) explains which project is which; [RUNBOOK.md](RUNBOOK.md) covers support.

Before any Supabase step: read the **project name in the top-left corner** (the green "PRODUCTION"
badge appears on every project). Do it on **staging first**, then production.

---

## 1. The business

- [ ] **Register the business.** You need a seller name, a registered address and, for Stripe live
  mode, business and bank details.
- [ ] **VAT: ask an accountant.** Do you need to charge VAT, from when, and do you sell to consumers in
  other EU countries (the EU-wide €10,000 threshold for digital services)? The answer decides step 6.
- [ ] **Update the legal pages:** send the registered name and full postal address, and the pages
  (privacy, terms, refunds, cookies) are updated in one PR. They currently name you personally,
  "Sofia 1000".
- [ ] **A lawyer's review** of the four legal texts, with `docs/DATA-INVENTORY.md`, before taking real money.

## 2. Email that reaches customers

Supabase's built-in mailer only delivers to your own team's addresses and a few per hour. Real couples
won't get confirmation or reset emails until this is done.

- [ ] Choose a provider: **Resend**, **Postmark** or **Brevo** (all have free tiers). They need a domain
  you own to send from (for example `hello@yourdomain.com`), with the DNS records they give you.
- [ ] **Supabase → Authentication → Emails → SMTP Settings → Enable custom SMTP:** host, port, user and
  password from the provider, sender name "Twofold", sender address on your domain.
- [ ] **At the provider: turn off link and open tracking.** Rewritten links break sign-in links.
- [ ] **Authentication → Emails → Templates: paste in our two emails** (staging first, then production).
  Each speaks the language the couple signed up in, English otherwise. Open the file on GitHub, use
  "Copy raw file", and replace everything in the field:

  | Template in Supabase | Subject | Body |
  |---|---|---|
  | Confirm signup | `supabase/templates/confirmation.subject.txt` | `supabase/templates/confirmation.html` |
  | Reset password | `supabase/templates/recovery.subject.txt` | `supabase/templates/recovery.html` |

  Both show the envelope from `<Site URL>/mail/letter.jpg`, so **Authentication → URL Configuration → Site URL**
  must be the live address without a slash at the end. To change how they look, edit `letter()` in
  `api/_lib/emails.ts`, run `node scripts/mail-templates.mjs` and paste them again.

  The dashboard's preview may not show the language choice; the real email does. When a file changes in
  the repo, paste it again: nothing copies it over for you.
- [ ] **The other six emails** (welcome, partner invitation, new reply, reply-by reminder, receipt, account deleted) are
  written in `api/_lib/emails.ts`, but nothing sends them yet. Once the provider is chosen: its key in Vercel, the
  sending code, and the provider named in the privacy policy (lawyer).
- [ ] **Authentication → Rate Limits:** raise "emails per hour" to suit (the provider's limit applies anyway).
- [ ] **Check:** sign up with a new address you own on the live site; the email arrives within a minute
  and the link signs you in. Then try "Forgot password?". Do it once more with the browser set to
  French, German, Spanish or Italian: both emails arrive in that language.

## 3. Where sign-in links may lead

Sign-up, magic-link and reset emails send the person back to the page they started on. Supabase only
allows addresses on its list.

- [ ] **Production → Authentication → URL Configuration:** Site URL `https://planning-made-easy.vercel.app`;
  Redirect URLs include `https://planning-made-easy.vercel.app/**`.
- [ ] **Staging → the same screen:** Redirect URLs include
  `https://planning-made-easy-*-one-man-army-eaf1.vercel.app/**` (every preview).
- [ ] **Check:** a magic link requested on a preview opens that preview, not production.

## 4. Bot protection on sign-in (Block 11)

- [ ] **Staging:** Authentication → Attack Protection → Captcha on → Turnstile → the test secret
  `1x0000000000000000000000000000000AA`.
- [ ] **Production:** the same, with the real Turnstile secret (Vercel `TURNSTILE_SECRET_KEY`, Production).
- [ ] Vercel `RATE_LIMIT_HASH_KEY` (Production and Preview, different values): a long random string, e.g. `openssl rand -hex 32`. Used only to hash visitors for rate limits, so rotating the Supabase or Turnstile keys later doesn't reset them.
- [ ] **Check:** sign in on the live site. If it says "captcha protection: request disallowed", the secret
  doesn't match the site key `0x4AAAAAAFX08Z2NQsVJGx6D`: turn captcha off and recheck.

## 4a. The founding list (before payments open)

While Stripe isn't live, couples can ask to be told when they can pay, at the founding price
(`/founding`, and "Tell me when I can pay" in the upgrade window). It is off until you switch it on.

- [ ] **A lawyer approves the privacy wording** in `docs/legal-drafts/founding-list-privacy.md`, and it
  goes into `src/legal/privacy.md`.
- [ ] **Vercel → Settings → Environment Variables → Production:** `VITE_FOUNDING_LIST` = `1`. Then
  **Redeploy** (the app reads it at build time). While it is on, `api/create-checkout` refuses to
  start a payment (409): Upgrade puts the couple on the list instead.
- [ ] **Check:** open `/founding` on a phone, join with your own address, and see the row in Supabase
  (Table editor → `founding_list`).

## 5. Payments: Stripe live mode

- [ ] **Open payments to the founding list:** checkout already charges the founding price (`FOUNDING`
  in `src/lib/plans.ts` and `api/create-checkout.ts`: first 50 couples, or until 31 March 2027;
  migration 0025 counts the seats). Set `VITE_FOUNDING_LIST` to nothing and redeploy, then email
  everyone in `founding_list` once (that is all they agreed to).

- [ ] **Activate the Stripe account** (business details, bank account, identity).
- [ ] **Settings → Customer emails:** turn on **Successful payments** and **Refunds** (Luma refunds
  duplicate payments automatically, Block 10, and the customer should hear about it).
- [ ] **Developers → Webhooks → Add endpoint** (in **live** mode):
  `https://planning-made-easy.vercel.app/api/stripe-webhook`, events
  `checkout.session.completed`, `charge.refunded`, `charge.dispute.closed`. Copy its signing secret.
- [ ] **Vercel → Settings → Environment Variables → Production:** `STRIPE_SECRET_KEY` = the live
  `sk_live_…`; `STRIPE_WEBHOOK_SECRET` = the live endpoint's `whsec_…`. Then **Redeploy** production.
- [ ] **Your profile → Communication preferences:** email on webhook failures.
- [ ] **Check:** buy Celebration on the live site with your own card. The planner unlocks within a minute
  and the webhook shows `200`. Then refund it in Stripe: the plan goes back to free (Stripe keeps its fee).

## 6. VAT (only if step 1 says so)

- [ ] **Stripe → Tax:** set your origin address and add your **registrations** (Bulgaria, and the EU OSS
  scheme if you sell to consumers in other EU countries).
- [ ] **Vercel → Production:** `STRIPE_AUTOMATIC_TAX` = `true`, then redeploy. Prices stay €49 / €99
  **including** VAT: the buyer pays the same, the VAT comes out of it.
- [ ] **Check:** a test checkout shows "Includes VAT" and the invoice in Stripe shows the tax line.

## 7. Watching it run

- [ ] **Uptime monitor** (UptimeRobot or Better Stack, free): HTTP check on
  `https://planning-made-easy.vercel.app/api/health` every 5 minutes; alert when not 200.
- [ ] **Errors (optional):** create a Sentry project and set `VITE_SENTRY_DSN` (Production), then redeploy.
  Without it, errors are in Vercel → Logs (search `[report:error]`).
- [ ] **Vercel plan:** the free Hobby plan is for non-commercial use. Move to **Pro** before selling.

## 8. Data safety

- [ ] **Supabase → Database → Backups:** check what your plan includes (Pro: daily, kept 7 days).
- [ ] **One restore test** into staging, then wipe staging: [ENVIRONMENTS.md](ENVIRONMENTS.md) →
  "Backups and a restore test". Note it in the RUNBOOK's restore log.

## 9. Staging that matches production

- [ ] **A separate Stripe sandbox for staging** (Stripe → the account switcher → create sandbox).
  Its test keys go into Vercel **Preview** env vars, and its webhook endpoint (same three events)
  points at a preview's branch address.
- [ ] Re-run step 2's email check and step 4's captcha check on a preview.

## 10. A custom domain (optional, whenever you're ready)

Moving from `planning-made-easy.vercel.app` to your own domain touches several places at once:

- [ ] **Vercel → Domains:** add the domain.
- [ ] **Vercel → Production env:** `VITE_PUBLIC_SITE_URL` = `https://yourdomain.com` (links sent to
  guests and the address Stripe returns buyers to), then redeploy.
- [ ] **Supabase (production) → URL Configuration:** Site URL and Redirect URLs to the new domain.
- [ ] **Cloudflare → Turnstile → the widget → Hostnames:** add the domain, or RSVPs and sign-in fail there.
- [ ] **Stripe → Webhooks:** the endpoint URL can stay on `vercel.app`, or move to the new domain.
- [ ] **Legal pages:** the privacy policy and terms mention `planning-made-easy.vercel.app`; ask for a PR.
- [ ] Old guest links keep working: `vercel.app` still serves the site.

## 11. Final smoke test (on the live site, with your own accounts)

- [ ] Sign up → confirmation email → planner.
- [ ] Create the wedding, add guests, invite a partner (second account) → they join.
- [ ] Two windows, two accounts: an edit in one appears in the other within seconds.
- [ ] Turn on "Open to guests" → open the invitation on your phone → RSVP → it appears in the planner.
- [ ] Buy a plan → unlocks → refund → back to free.
- [ ] Export my data → a JSON file downloads.
- [ ] Delete the test accounts (account menu → Delete my account).
