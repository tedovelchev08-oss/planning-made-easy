# The planner, tried whole (1 January 2027), and what Luxe should add

Every page of the demo in Chrome at 1440, 1180 and 375 wide: opened, measured, added to, searched, seated, printed, reloaded; seating also in the
dark look. **Sound:** no errors, nothing wider than the screen, no cut-off buttons, every button has a name, a reload keeps the page.
**Not tried:** a real phone, Safari, a real account with two people at once.
**Rows 1 to 8 were fixed the same day** (1 to 7 in the owner's list; PR 216). Rows 9 to 12 wait.

## Weak points, the most important first

| # | What | Why it matters | Plan |
|---|---|---|---|
| 1 | **The menu is ours, not theirs.** Four fixed dishes (`MEALS` in `data.ts`: herb chicken, sea bass, garden risotto, vegan Wellington); a couple can't write their own | Every couple has another menu, so "For the kitchen" is wrong for all of them | Everyone |
| 2 | **No invitation on offer asks guests what they'll eat** (the studio designs send `meal: null`; only the retired classic ones ask) | The couple types every meal in by hand | Celebration, beside drinks and allergies |
| 3 | **The printed sheet for the venue has no picture of the room**, only lists of names | The venue needs to know where the tables stand | Celebration |
| 4 | No way to say who sits together or apart; no families or households | The hardest part of seating, and PRODUCT.md promises it | Everyone |
| 5 | On a phone, Seating and Invitation aren't in the bottom bar | The two most used pages are behind the menu | Everyone |
| 6 | The gold + button on a phone covers the last row's controls (answers, prices, calendar) | Wrong taps | Everyone |
| 7 | The invitation page opens scrolled down, its title under the top bar, because the guide moves the page (`point()` in `Invitations.tsx`) | Looks broken on arrival | Everyone |
| 8 | Esc, or a tap beside a window, throws away what was typed without asking | A whole vendor lost | Everyone |
| 9 | **Done (#217).** Vendors: ten fixed kinds and no "Other" (cake, celebrant, jeweller) | | Everyone |
| 10 | **Done (#217).** Payments are only seen one vendor at a time; no list of what is due when | | Everyone |
| 11 | **Done (#217).** On a phone 129 guests are twelve screens long; small buttons in Budget and Vendors (31 to 35 px, should be 44) | | Everyone |
| 12 | **Done (#217).** No running order for the day to hand to the band, the photographer and the venue | | Celebration, or Luxe |

## Luxe today

Inside the planner Luxe adds three table colours, painted with plain gradients. All the rest of its €99 is invitations. What could carry it:

**A. The room, for real.** The seating room drawn with real things seen from above, rendered in Blender like the invitations:

- **Floors:** oak herringbone, black and white marble, terracotta terrace, lawn with a boarded path, castle parquet.
- **Dance floors:** mirror with their initials, chequered marble, parquet with a brass star, a lit floor, a painted rose.
- **Tables:** ivory linen, blush silk, green velvet, midnight velvet, bare oak, marble, mirror; with flowers and candles in the middle.
- **Chairs:** gold chiavari, cross-back wood, clear, upholstered. A guest's letters stay readable on every one.
- **Things:** grand piano, band, bar with bottles, cake, flower arch, photo corner, chandelier.
- **Day and evening:** one switch; the candles catch and the chandelier lights the floor.

**B. Useful on the day.** "Find your seat" for guests on the invitation they already have; menus, place cards and table numbers to print in the lettering of
their invitation; the day's running order as a link for the vendors.

**C. Seen from the door.** The couple's own room as a picture from the entrance, with their tables and colours. The most impressive and the most work; after A.

How A is built: each thing is one small picture with its shadow (webp, loaded only in this room and only for those chosen). The shapes, places and
sizes stay as `floor.ts` has them, so phones, zooming and printing go on as now; below `FAR` the plain map stays. Needs one migration
(`0006` allows four skins only; a floor, a chair and a dance floor are new columns). Every look can be tried on any plan; keeping it needs Luxe.
First two or three pictured rooms for the owner to choose from, as always.

## Five invitations that open like a letter (Celebration, €49)

Pictures: `Desktop\Work\renders\envelopes`, made by `art/blender/invitations/envelopes.py`. All in daylight. Celebration goes from 7 designs to 12.

| Name | How it opens | Further down, so it doesn't go flat | The reply |
|---|---|---|---|
| **Olive Branch** | A pull on the silk bow: it falls open, the flap lifts, the card slides up | The branch goes on growing down the page; each hour hangs on a twig, the sun crosses the linen | Tie a ribbon for each guest |
| **Pressed Flowers** | Two leaves of tracing paper unfold and the petals lift | Sheets of a flower press; another flower for every hour, seen through the paper until you reach it | Press a flower for each guest, their name beside it |
| **Midnight Seal** | The wax cracks in two; the lining is gold | Cards drawn one by one from blue pockets, each with another gold lining | Pour the wax and press the seal |
| **Par Avion** | A brass knife slits the top; the letter slides out | A journey in post: stamps for the hours, postmarks, a picture postcard of the venue, a luggage label for travel | Stick a stamp for each guest and post it |
| **Paper Lace** | Two doors of cut paper swing open and their shadows slide away | Layers of cut paper, each hour behind a little door, the shadows turning with the time | Open a door for each guest |

Each is a page of its own with its own reply, not one layout dressed five ways. Retire nothing for them. Plaster's envelope was rejected twice: these must
beat it on a real phone, so one is built whole first and judged before the other four.
