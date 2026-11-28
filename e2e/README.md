# End-to-end test

`money-path.spec.ts` walks the path a couple and a guest take: sign up, set up the
wedding, add a guest, open the invitation, the guest says yes, the couple sees it.
It runs in CI (job "End-to-end") against a local Supabase and the real `/api`
functions, which `vite` serves through `e2e/vercel-api.js` when `E2E_API=1`.

Locally:

```bash
supabase start
eval "$(supabase status -o env)"
export VITE_SUPABASE_URL=$API_URL SUPABASE_URL=$API_URL VITE_SUPABASE_ANON_KEY=$ANON_KEY SUPABASE_SERVICE_ROLE_KEY=$SERVICE_ROLE_KEY
export VITE_TURNSTILE_SITE_KEY=1x00000000000000000000AA TURNSTILE_SECRET_KEY=1x0000000000000000000000000000000AA
npx playwright install chromium
npx playwright test
```

The test refuses to run against anything but a local Supabase. With a Stripe test
key in `STRIPE_SECRET_KEY` (`sk_test_…`) it also checks that checkout hands over
to Stripe; in CI that key is the optional repo secret `STRIPE_TEST_SECRET_KEY`.
