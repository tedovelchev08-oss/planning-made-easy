# Design audit, 2026-11-15 (parked)

Phone-size (375x812) pass over the 16 invitation designs and the Golden Hour prototype, with a
full sample couple and no photo. Stills only: openings and motion were not judged. Parked by the
owner the same day in favour of a code audit; pick up from "Do first".

## Verdict
Most designs are a strong first screen on the same page (details, story, schedule, questions,
form, footer). Only Celestial, Red Thread, Riviera, The Tide and The Inscription carry their idea
through to the reply. Glasshouse and Plaster should be retired or rebuilt. Luxe holds three of the
weaker designs (All In, Liquid Gold, Picture House).

## Visible bugs
- Liquid Gold: the floating "A & B / Menu" has no backing and collides with text while scrolling.
- All In: the fanned cards cover the top of the first name at phone width; empty grey square on
  the Ace when there is no photo.
- Art Deco: a solid black block where the story photo goes when there is no photo.
- Palm Springs: footer prints "Palm Springs" on any wedding (reads as the place).
- Golden Hour: the clock pill sits on top of each heading as it scrolls under.
- The Crossing: chart labels looked mirrored in a still; check on a phone.

## Patterns
- 15 of 16 designs have no link-preview image, and none shows the couple's names in the preview.
- 12 of 17 have 17+ pieces of text under 12px (tracked capitals).
- About 30 font families across the set; Celestial still uses Italiana. **Italiana done 2026-12-12:**
  Celestial's display lines are Cormorant Garamond Light, like the link picture; Italiana is gone
  from the shared fonts. **Fonts measured 2026-12-12:** each design downloads only the faces it
  uses (2 to 7; the 31 families are spread across 16 designs, each a design's own voice). Cut: the
  faces used for a single line (Amalfi's Cormorant, Art Deco's Cinzel), and FAQ answers and the
  menu's & no longer fall back to a font that isn't shipped (Plus Jakarta Sans, Georgia).
- Eight designs print the design's product name in the guest footer.
- Empty-photo states unfinished: Art Deco, All In, Red Thread, Amalfi. **Done 2026-12-12:** without a
  photo, the frame steps aside and the story stands alone, centred (Red Thread's frame gets
  `.no-photo`; Amalfi hides an empty print). A new design should never show an empty photo box.
- English only; three different date formats. **Dates done 2026-12-12:** every date follows the
  couple's locale (US: June 12, 2027 and 06 · 12 · 2027; elsewhere 12 June 2027 and 12 · 06 · 2027;
  German 12. Juni). Each design keeps its own style (spelled out, dotted numerals); no ISO dates.

## Do first
1. Per-couple link preview (names, date, the design's look). **Done 2026-12-12:** `/api/invite-image` draws the couple's names, day and place in their design's look; `/invite` points `og:image` at it.
2. Fix the visible bugs above. **Done 2026-12-12** (Golden Hour's is the prototype's; The Crossing's labels weren't mirrored, but long names broke mid-word, fixed).
3. 12px floor for text in every design. **Done 2026-12-12:** `luma-bridge.js` raises any text under 12px to 12px (lettering drawn into artwork is marked `data-tf-art` and left: The Crossing's chart cover, All In's cards); menus and lines that no longer fit were tightened.
4. Remove design names from guest footers. **Done 2026-12-12:** the footer shows the wedding's town.
5. Phone-check the openings of Palm Springs, Palm Shadow, Tide, Picture House, Liquid Gold,
   Inscription, The Crossing. Glasshouse and Plaster retired 2026-12-19. **Timing fixed 2026-12-19:** the openings of
   Picture House, Liquid Gold, Red Thread and Glasshouse now start once the page shows, not while the
   couple's details load. How they look on a real phone is still to check.

## Ideas kept for later
Guest's name set into the material; the reply as each design's finale; a living invitation that
fills as guests say yes; day-of mode from the schedule; "sunsets to go" on return visits; the
couple's photo printed in the design's material; tilt to move the light; ambient sound, off by
default; the couple's own closing line instead of the design name.
