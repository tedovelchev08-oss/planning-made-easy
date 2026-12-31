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
| 6 | **Dark mode** | Nothing | **Built and live (2026-12-31): black silk** | Owner: try it on a real phone |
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

**Built the same day: the owner chose 1, black silk (`src/theme.css`, end of DESIGN.md). What follows is the plan it was built from. The looks pictured:** 1 black silk, 2 midnight blue, 3 green velvet
(`Desktop\Work\renders\previews\dark-1-black-silk.jpg`, `dark-2-midnight-blue.jpg`, `dark-3-green-velvet.jpg`).

| | ground | card | raised | words | quiet words | gold words | main button |
|---|---|---|---|---|---|---|---|
| 1 silk | #0d0c0b | #1b1815 | #26221d | #f0e7d5 | #b2a691 | #ddbe82 | #c9a86a |
| 2 blue | #0d1426 | #162038 | #202c49 | #eceae2 | #a4aec6 | #e8cd96 | #e2c892 |
| 3 green | #0b1a15 | #132821 | #1c362d | #f1ead9 | #a4b8aa | #e2c484 | #d6b470 |

**What turns dark:** the planner, its windows and sheets, setting up, and paying. **What stays as it is:** every invitation (also inside the planner's preview: guests see its real
colours), the home page and sign-in (their own look already), printed sheets (always white), legal pages.

**How it is chosen:** in the account menu, *Light, Dark, Automatic*. Everyone starts on Light, so nobody's planner changes by surprise; Automatic follows the phone. It is kept on the device,
each partner has their own, and it is set before the first paint, so there is no white flash (a small file of our own: inline scripts are not allowed on app pages). Add it to the cookie policy's list.

**Order of work** (each step is its own pull request, and the light planner must look exactly the same after 1 and 2):

1. **Name the colours.** `planner.css` has nine; add raised, quiet words, words on the main button, yes, waiting, no, hover, shadow, input.
2. **Replace the hand-written ones,** about 400 in 27 files (`Seating.tsx` has 67, then `Checkout`, `ui`, `Shell`, `CalendarCard`, `Guests`, `Vendors`). Pictures of every page before and after are compared dot by dot. A test then refuses new hand-written colours in the planner.
3. **The dark set** for the chosen look, and the switch, in five languages.
4. **The awkward corners by hand:** the four table skins and seats in the seating room, charts and progress lines, the ring marks on tasks, the date picker, the cookie note, the browser's own bar (`theme-color`), scroll bars and autofilled fields.
5. **Check:** every page and window, phone and laptop, both modes; words at least 4.5 to 1 against what they stand on, marks and field edges 3 to 1; a real phone at night.

**Traps found while picturing it:** black buttons vanish on black, so the main button turns gold; black parts of a progress line vanish too; the ring marks are drawn by `::before`, which a search for classes misses.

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
| Vercel Pro (the site) | about $20 a month | **By the launch at the latest** | The free plan is for non-commercial use, and its 10 GB for old versions of the site ran full on 2026-12-31: over it, Vercel can refuse new versions |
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
