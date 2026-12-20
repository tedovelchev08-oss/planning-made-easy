# Draft for the lawyer: the extra questions on the reply, in the privacy policy

**Status: draft, not legal text.** Written by the developer, not a lawyer. `src/legal/privacy.md`
has not been changed.

## What the feature does (facts, from the code)

- A couple can switch on up to three extra questions on their invitation's reply: what a guest would
  like to drink (a fixed list, including "Nothing alcoholic"), whether they want a seat on the
  transfer, and any allergies (free text, up to 200 characters). All are off until the couple switches
  them on, and a guest can leave each one empty.
- The answers are stored with the reply (`rsvps.details`, migration 0027). Only the couple can read
  them. They are deleted with the wedding, like the rest of the reply.
- When the couple adds a reply to their guest list, the allergies are copied to that guest's dietary
  note. The planner also shows totals for the caterer and the driver.
- "Good to know" (where to stay, getting there, children, gifts) is written by the couple and shown to
  guests. It collects nothing from guests.

## Points for the lawyer to decide

1. Section 3 lists what we store from a guest's answer: "their name, attendance, meal choice, an
   optional note and an optional plus-one". It should also name **drinks, seats on the transfer and
   allergies**.
2. Section 4 covers "dietary requirements and notes" and mentions allergies there. Is that wording
   enough now that allergies can be asked for directly? Can a choice of drink say something about
   health or beliefs, and should it be named?
3. Does the guest need a line beside the allergies question saying who will see the answer?
