# To the launch: January 2027

The owner's list of 2026-12-31, in the order it is built. The owner buys the domain around **8 January**.
Anything visual comes to the owner as **at least three pictured options** before it is built.
The owner's own steps are in [GO-LIVE.md](GO-LIVE.md); the marketing groundwork is in [FOUNDER-FINDINGS.md](FOUNDER-FINDINGS.md).

| # | Piece | What exists | What to do | Waits for |
|---|---|---|---|---|
| 1 | **Help for customers** | An email address in the legal pages | A help page with real answers, then a helper on it that answers only from those answers, says it is an assistant and not a person, and hands over to email when unsure | Owner: choose the look; an AI account with a monthly limit for the helper |
| 2 | **Cookies and privacy** | The note is honest. Both policies still say "no analytics", but `report.ts` counts five steps (`luma:funnel` on the device) | Decide: stop counting, or say so. List everything stored on a device. Draft in `legal-drafts/`; add the helper (1) and the email provider (3) | Lawyer's yes |
| 3 | **Emails** | Confirm your address, new password (`supabase/templates/`, five languages) | One look for all: welcome, partner invitation, new reply, reply-by reminder for the couple, receipt with what the plan includes, account deleted | Domain, email provider |
| 4 | **Loading screen** | None: pages open on an empty screen | One short, light moment; never makes anyone wait longer; still for people who turn motion off | Owner: choose |
| 5 | **404** | A plain page with petals, translated | A better one from the world of the invitations | Owner: choose |
| 6 | **Dark mode** | Nothing | Plan first, see below | Owner: choose the look |
| 7 | **Last planner fixes** | Ideas not built: Seating and Invitation in the phone's bottom bar, a shorter guest list on a phone, households, due dates in the budget | A full walk through every page on a phone and a laptop, then the fixes | |
| 8 | **Marketing and social media** | A strategy, prices, real screen recordings (`marketing/recordings`) | See below | Domain, accounts made by the owner |

The château invitation is finished beside this; it must not hold up the launch.

## Dates

- **1 to 7 January:** 1, 2 (draft to the lawyer first, since it waits the longest), 4, 5, 7, and the dark mode plan.
- **8 January:** domain, then email provider, sign-in links and Turnstile (GO-LIVE 2, 3, 4, 10). Emails go live after that.
- **From 11 January:** open to couples on the **free** plan, and the social accounts start.
- **Taking money** waits for the registered business, the lawyer and Stripe live. If those aren't ready, launch free and
  collect the founding list (`/founding`, already built), rather than move the whole launch.

## Dark mode, planned first

- **Only the planner** (and sign-in). Invitations keep their own colours for guests; the home page is dark already; printed sheets stay white.
- Colours are partly tokens and partly written by hand in about 27 files. Every colour becomes a token first, with no visible change. Only then the dark set.
- Follows the phone's own setting, with a switch: light, dark, automatic. Remembered on the device (so it goes in the cookie policy), and set before the first paint, so no white flash.
- Every page checked for contrast (4.5:1 for text) in both, on a phone and a laptop, with charts, the seating room, maps and pictures.

## Social media with little of the owner's time

The aim: the owner spends about ten minutes a week.

1. **A maker:** once a week it films the real invitations opening (the same way as `marketing/recordings`) and cuts short clips, with captions in the brand's voice.
2. **A planner:** it sets out the week: what goes where and when (Pinterest, Instagram, TikTok first).
3. **The owner approves** the week in one look. Nothing is posted without that.
4. **A scheduler** posts the approved ones through each network's official access.
5. **A listener:** drafts answers to comments and messages, and reports each week what brought sign-ups. A person sends the answers.

Rules: real product only, no invented couples or reviews, AI-made pictures and voices are labelled, and no automatic liking, following or messaging (networks close accounts for it).

## What to buy, and when (prices seen 2026-12-31; check the page before paying)

| What | Price | When | Why |
|---|---|---|---|
| Domain | see the registrar | 8 January | Emails and trust depend on it |
| Vercel Pro (the site) | about $20 a month | Before selling | The free plan is for non-commercial use |
| Supabase Pro (accounts, weddings, photos) | $25 a month | Before real couples | Free projects pause after a quiet week and have no daily backups |
| Emails (Resend, for example) | free to 3,000 a month and 100 a day; then about $20 a month | 8 January | Real couples get no sign-up email without it |
| Stripe | nothing monthly; roughly 1.5% + €0.25 of a European card payment | When the business is registered | Taking money |
| The AI helper | paid by use, with a monthly limit | With piece 1 | |

So about **$45 a month** at the start, plus the domain. Business registration, accountant and lawyer are separate.

## How many people it can take

Estimates from the plans' published limits and our file sizes. **Not load-tested.** Do that on staging, never on production.

| | Free plans | Pro plans | What fills it |
|---|---|---|---|
| Weddings stored | a few thousand (500 MB) | tens of thousands (8 GB) | about 100 to 200 KB a wedding, photos apart (a guess: measure on staging) |
| Planners open at the same moment | 200 | 500, then paid by use | one live connection each |
| Couples' songs and photos sent to guests | 5 GB a month, about 2,500 openings at 2 MB | 250 GB, about 125,000 | a song can be 8 MB, so one busy wedding with music weighs most |
| Invitations opened | about 15,000 a month | the same in the first tier (1 million requests), then $20 a month for ten times more | an invitation is 25 to 100 small files; the file count runs out before the size |

To do, cheapest first: let browsers keep the designs' files (they ask again on every visit now: `max-age=0`), fewer files in Passage
(72 pictures), a smaller copy of songs, then a load test on staging.

## Stripe prices

Nothing to type in: `api/create-checkout.ts` makes each price in Stripe the first time someone buys. €49 and €99, or €39 and €79
for the first 50 couples or until 31 March 2027. The amounts live in `src/lib/plans.ts` and `api/create-checkout.ts` (a test keeps them alike);
**changing an amount later also needs a new lookup key** if the old price already exists in Stripe. In test mode first: buy each plan, the upgrade, a refund, and check
that the webhook reads its message on Vercel (never confirmed yet).
