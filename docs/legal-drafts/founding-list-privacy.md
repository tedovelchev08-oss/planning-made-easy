# Draft for the lawyer: the founding list in the privacy policy

**Status: draft, not legal text.** Written by the developer, not a lawyer. Nothing here is live:
the founding list stays switched off on the live site (`VITE_FOUNDING_LIST` unset) until this
wording, or the lawyer's version of it, is in `src/legal/privacy.md`. See `docs/GO-LIVE.md` 4a.

## What the feature does (facts, from the code)

- Before payments open, anyone can leave an email address at `/founding` to be told once, when they
  can pay for a plan at the founding price (first 50 couples, or until 31 March 2027). They may also
  give a wedding date. They must tick: "Email me once, when payments open. Nothing else, and I can
  ask to be taken off at any time." Without the tick nothing is sent to the server.
- A signed-in couple can press "Tell me when I can pay" in the upgrade window instead of paying.
  That stores their account's email address and the plan they wanted. There is no separate tick
  there: pressing the button is the request.
- Stored: email, the page's language, wedding date (if given), plan wanted (if any), the account
  (if signed in), where it came from (page or upgrade window), when consent was given.
  Table `founding_list` (migration 0024); only the server can read it.
- The visitor's IP address and browser signals go to Cloudflare Turnstile for the spam check, as on
  the guest answer page. A one-way code made from the IP address counts tries per hour.
- One row per address. Deleting the account deletes the row. Anyone can ask to be taken off.
- We plan to send **one** email to each address when payments open, and then delete the list.

## Points for the lawyer to decide

1. **"We don't send marketing emails"** (Summary, and section 2). Is a single "payments are open,
   here is your founding price" email marketing? If so, these sentences need changing, not only
   adding to.
2. **Legal basis:** consent (the tick) for visitors. For a signed-in couple pressing the button,
   is that consent, or a step at their request before a contract?
3. **How long we keep it:** proposed "until we send that one email, and at the latest 30 April
   2027" (a month after the offer ends).
4. Whether the upgrade window needs its own tick as well.

## Proposed wording

**Summary, replace the "What we don't do" line with:**

> - **What we don't do:** we don't sell personal information, show advertising, or use cookies. We
>   don't send marketing emails, except the one email you can ask for on the founding list (section 1).

**Section 1, add after "Payment information":**

> **The founding list.** Before payments open, you can ask us to tell you when you can buy a plan
> at the founding price. We then keep your **email address**, the language of the page, and, if you
> give them, your **wedding date** and the **plan** you want. If you ask from your account, we use
> your account's email address. We use this only to send you **one email**, when payments open.

**Section 2, add to the list:**

> - **tell you when payments open**, once, if you asked to be on the founding list;

**Section 3, under Consent, add:**

> For example, the founding list: you ask to join it by ticking a box (or by pressing "Tell me
> when I can pay" in your account), and you can ask to be taken off at any time.

**Section 6, Cloudflare line, change "shown to guests when they answer an invitation" to:**

> shown to guests when they answer an invitation, and to visitors joining the founding list.

**Section 9, add:**

> - **The founding list:** until we have sent the one email you asked for, and at the latest
>   30 April 2027. If you delete your account, or ask us, we remove you sooner.
