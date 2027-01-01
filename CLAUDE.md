# Twofold: notes for Claude

Twofold (formerly "Luma") is the wedding planner two people share. React 18 + Vite + TypeScript,
Supabase (Postgres, RLS, storage), Stripe Checkout, Vercel (`api/*.ts` functions), Vitest + pgTAP.
Live: https://planning-made-easy.vercel.app (no own domain yet).

Read before designing or writing copy: `PRODUCT.md` (who it's for, plans, brand commitments) and
`DESIGN.md` (tokens, type, components). Operations: `docs/GO-LIVE.md`, `docs/RUNBOOK.md`,
`docs/ENVIRONMENTS.md`, `docs/BACKEND.md`. Making invitation pieces in Blender: `docs/BLENDER.md`.

## Two computers, one project

The owner works on a Windows PC at work and a Mac at home, each with its own Claude chat and its
own clone of this repo. Chats don't share history; this file and git are the shared memory.

- **Start of a session:** `git pull` on main before anything else.
- **End of a session:** commit, push, and open or update the PR. Then update **Status** below.
- Never have both machines editing the same branch at once. One branch per piece of work.

## Rules that have cost real time before

1. **Migrations apply to production automatically when merged to main.** Never edit a migration
   that is already on main; add the next number. Keep them idempotent. Test with
   `supabase db reset && supabase test db` before the PR.
2. **Never write to production to test.** Use local Supabase or the staging project.
3. `"engines": {"node": "22.x"}` in `package.json` is load-bearing (removing it crashed every
   function). Don't touch it.
4. **Never add or loosen a policy, grant or check to make a test pass.** Fix the test instead:
   go through the real path (an RPC), not around it.
5. pgTAP fixtures: `authenticated`/`anon` can't create objects in `public`. Create helper tables
   and fixture rows at the top, as postgres, before the first `set local role`; don't drop them,
   `rollback` does. CI prints failing pgTAP lines as annotations: read them before changing code.
6. RLS restricts rows, not columns. Plan and ownership columns are locked by a trigger.
7. Secrets live in Vercel / Supabase / GitHub settings, never in the repo or the chat. Server-only
   secrets never get a `VITE_` prefix.
8. Green CI isn't the whole report: show pgTAP output, curl against a preview, or phone (375x812)
   and desktop screenshots, whichever fits the change.

## Status (update at the end of every session)

As of 2026-12-28:

- **Owner's rule, 2026-12-28: "always give me atleast 3 options before starting to do something".** Show at least three
  options with pictures and wait for the choice before building any design. The owner wants honest disagreement.
  Feedback on the last six: openings are great, then the pages go flat (one colour, only text); no plus/minus buttons in
  replies (Celestial, Riviera, Amalfi, All In, The Picture House have them: tap the object itself instead); Celestial's
  hours on plain stars only and no compass-like dials; Palm Springs too cluttered on a phone, wants a hot pink "GTA 6"
  mood (our own look, never their artwork); Riviera's black split-flap menu and beige page go.
  **Chosen and built (same day).** Celestial exactly as on the live site, with only the telescope opening in front ("nothing new"). The Tide keeps
  its daylight sand, with something along the way (clear water, a rowing boat, footprints, a parasol, a gull's shadow), and opens on a
  turquoise sea under a big gold sun. The two other Tide ideas are designs of their own:
  **Under the Surface** (`undersea`: `luma-undersea.js`, `dive.js`; the page dives from the sea's skin to the bed and back) and
  **Dinner on the Shore** (`shore-dinner`: `luma-dinner.js`, `lamps.js`; reply = take a seat, its candle lights). `lamps.js` adds up
  pictures taken one light at a time (`shore_dinner.py` passes), so any candle can be lit, dimmed or flicker; use it for other night scenes.
  Palm Springs is a neon ocean strip (`ocean_strip.py`), Riviera a luxury suitcase that goes to sea (`yacht.py`).
  **Replies without plus/minus (owner: "your choices are good go with them"):** Amalfi turns a tile in the wall for each guest, All In turns a
  card (an ace with the guest's name; its corner turns it back), The Picture House pulls a ticket (each extra one can be handed back).
  `tap-replies.test.ts` keeps plus and minus buttons out. `git stash` on the Windows laptop ("one beach, one day") was rejected: don't use it.
  **New themes, twelve pictured ideas (waiting for the owner's choice; build none before it):** `art/blender/invitations/new_ideas.py`, stills in
  `Desktop\Work\renders\ideas`: 1 gate, 2 wings, 3 nave (heaven); 4 bloom, 5 door, 6 bouquet (flowers); 7 villa, 8 aisle, 9 model (venue);
  10 bandit, 11 reels, 12 jackpot (slots). `rose_mesh` + `veined` make a real garden rose (no petal cuts another). Official free Blender add-ons are in
  `Desktop\Work\blender-library\addons` (set `BLENDER_USER_EXTENSIONS` to it): sapling_tree_gen, easy_clouds, ivygen, dynamic_sky; Bagapie doesn't load.
  **Owner on the twelve: likes the gate, but "a bit pale and souless ... missing the wow effect".** So: one strong light from behind, deep
  skies, big scale, no soft light from everywhere. Three bolder gates were shown, the owner said "build the three" and **all three are built**:
  **Starlight** (`starlight`: the hours are marble steps whose lanterns catch as you reach them; reply = light a star), **Sunrise** (`sunrise`: the
  sky has the colours of the hour you have reached, read from the couple's own times; reply = let a dove fly) and **Paradise** (`paradise`: roses climb
  the page's edges and one opens at every hour; reply = touch a bud). All open on a film up the steps to a gate. Shared: `_shared/gate.js` + `gate.css`
  (film, names above the arch, corner object, `G.along` for light that changes down the page); renders `gates.py`, `gate_parts.py`, `pack_gates.py`.
  Clouds are rendered once in white under three lights and coloured afterwards, so one set serves any sky. Dictionaries v=18, bridge v=34.
  **The owner chose from fifteen bolder pictures** (`bold_ideas.py`, stills in `Desktop\Work\renders\bold`): build **the meadow (1)**, **the wisteria
  day and night (2, 3) as one boat ride**, **the rose on the lake (5)**, **the white island (6)** and **the slot palace (15)**; not the cliff (7).
  **Passage is built** (`passage`: `luma-passage.js`, `passage.py`, `passage_parts.py`, `pack_passage.py`): a film takes the boat in under the wisteria,
  then the page is 72 pictures of the way (`tall-NN`, `wide-NN`), noon to sunset, drawn on a fixed canvas: between two pictures the flowers swell
  and the boat (the `hull` outline in `VIEW`) stays put; it comes to rest on a whole picture. Words hang on a sign, linen and lanterns; reply = take an oar.
  To go down a way like this again: render at 24 samples with the light tree off (4 to 9 s a frame; 48 samples and 40 transparent bounces took 70 s).
  Blender sometimes crashes on quitting or mid-run: scripts skip finished frames, so run again; start long queues as a background job of the chat (`Win32_Process.Create` queues were closed from outside twice).
  **Waiting for the owner's choice instead of the cliff** (`venue_ideas.py`, `choose-venue-2.jpg`): A balloons over rose fields, B a chateau with
  fountains, C a glass house on an alpine lake. **All the chosen ones are built; the owner picked the venue: B, the château.** **Being built: `chateau`**, a walk through a castle
  (script: `docs/CHATEAU-SCRIPT.md`; `chateau.py`, `chateau_parts.py` = mouldings, gilding, columns, silk, doors). All eight rooms stand (hall, gallery, suite, chapel, orangery, banquet,
  ballroom, garden; one still each: `chateau.py -- look-<room>-<tall|wide> <out> 10`, 25 to 40 s, the garden 2 min), pictures in `Desktop\Work\renders\previews\chateau-*.jpg`.
  **Owner, same day: the library goes, a dressing room comes ("the entire thing should be a wedding journey in a castle").** Chosen: the morning suite (her gown, his suit on
  stands) before the chapel, and the gown and suit, worn by nobody, again under the arch, dancing in the ballroom and in the garden. `chateau_attire.py`: the suit; `chateau.py -- look-<chapel|ballroom|garden>-tall <out> pair`. **Owner: "the idea is a killer", but the first suit "looks a bit funny": it is recut as a model's dinner suit** (judge it with `look-fitting-wide`, an empty
  studio). The library is gone; order in `ROOMS`: hall, gallery, suite, chapel, orangery, banquet, ballroom, then the garden. Its notes move: travel and stays to the hall, dress code to the
  suite, gifts to the banquet. **Owner on the first gown: "i want somethink amazing and magestic every brideto be in lovewith it", then chose
  "this one": the Cathedral gown** (`chateau_gowns.py`: pleats drawn from waist to train; lace drawn by `lace.py`; also there: 2 Starfall, 3 Royal Lace). `wedded()` puts it with the suit in chapel, ballroom and garden.
  **Owner: "start fixing and enchaning everythimg the same you did with the suit and the dress go up andabove": every room is refitted** (`chateau_rich.py`, ornament drawn by `ornament.py` into
  `renders\chateau\lace`, 14 s): gilded arabesques and friezes (`Riches.arabesque`, `border`), woven carpets (`rug`, `climb` for stairs), painted ceilings from a real CC0 sky (`heaven`; delete its `sky-<name>.jpg` after changing
  tones, it is cached), garlands, a porter's cart, a board of golden keys, her shoes, rings, candelabra, lanterns, a six-tier cake. Judge the objects alone with `look-things-wide 1|2`.
  **The walk is `chateau_walk.py`**: 249 pictures a shape from the front door to the fireworks (`way()`, `eye()`), every room with its own light; while doors open, the next room is taken from the same
  spot (layer b) and laid into the hole of the first (layer a); `join` lays them together, grades them and writes `walk-<shape>.json` (where the door leaves and fountains stand in each picture, for words and taps).
  The pair turns as you pass (`turn`), the fireworks open one by one (`bursts`). Output `renders\chateau\walk-<shape>`; finished pictures are skipped, so just start it again. Full size about 10 to 15 s a picture.
  **The walk is rendered whole (2026-12-29), both shapes, 249 pictures each**, joined in `renders\chateau\walk-<shape>`; films `renders\previews\chateau-walk-<tall|wide>.mp4`. Never render two orangeries
  at once (fills the 8 GB card). Next: the gates film (three pictures first), then the page.
  **The lag, found and fixed in a test (2026-12-31):** the first ballroom test froze for 2.3 s on a slowed processor, because its pictures were unpacked on the thread that draws. The same address,
  `https://claude.ai/artifact/5jXKKNdwn35Fem428fnWs2` (source then `renders\ballroom-test\v2`: `pack.py`, `film.mjs`, `test.mjs`), now has two ways: **1. It carries you** (a swipe plays a real film, 60 pictures a second,
  to the next stop and back; 5 MB each way, none dropped) and **2. You lead** (scroll; a worker unpacks, one picture a frame goes to the graphics chip). Both need four times the pictures
  (`chateau_walk.py -- <room>-<shape> <out> q1|half|q3`, then `join ... q1|half|q3`): only the ballroom, tall, has them; the other rooms are hours of rendering. **Wait for the owner's choice before that**
  (recommended: 1). Never measure smoothness while Blender renders. The last picture of a room has no q3 (`Image too small`): not needed.
  **Home page below the opening, rebuilt (2026-12-31):** `DesignGallery` = one world over the whole screen (arrows, swipe or thumbnails, the live page with the visitor's names over its picture), `Together` = the planner and
  a phone rendered in Blender (`art/blender/home/phone.py`) in the castle's morning suite, `Pricing` = three doors (on a phone one stands open). The guest section and `ld.guests.*` are gone. A new design needs
  `inv-`, `wide-` and `thumb-<id>.webp` in `public/landing` (`scripts/landing-shots.mjs [wide]`; the thumb is a 128x176 crop of `inv-`) and a place in `FIRST`; planner pictures: `scripts/plan-shots.mjs` (five languages).
  Still to come: two gowns or two suits as a choice. After that: the walk through them, the gates film, then the page. The gallery's paintings are the finished designs' own pictures (`public/designs`). A scan of patterned silk can have a nearly black colour map: dye it by its
  roughness map (`Mats.silk`). Thousands of drops or sparks go in one mesh (`drops`).
  **Jackpot is built** (the slot palace; `jackpot`: `luma-jackpot.js`, `jackpot.py`, `pack_jackpot.py`): a neon heart lights, the reels fly and land on the names. The machine stays put and
  scrolling turns its reels from stop to stop (`stops`, every fourth cell; `rows()` puts words in the three windows, `WINDOWS`/`PRINT` are where `jackpot.py` prints them, one set for phones, one for wide screens: the phone's picture is wider so the lever shows whole); each stop has its own
  colour of room, which comes down as a gauze (a plain fade from red to green is brown halfway). Day, story and Good to know are tickets. Reply = turn a coin per guest, pull the lever; a yes
  makes the machine pay out. A `filter` on an element flattens `preserve-3d`: put shadows beside it.
  **Aegean is built** (the white island; `aegean`: `luma-aegean.js`, `aegean.py`, `pack_aegean.py`): a film draws back from a swinging bell to a village at noon; then the page goes
  down between white houses to the sea, and sky, walls and flowers turn from noon to gold, dusk and night by the couple's own hours (`hourOf`). `--u` is one metre: a house is four pictures
  (one an hour) over a strip of wall that stretches with the words. Reply = ring a bell per guest (they hang above the form, so tests look in `#rsvp`). `gate.css` owns the class `top`: don't reuse it. Neighbouring houses share a wall just behind their fronts (`sides`): a slit between two renders black.
  **Wildflower is built** (the meadow; `wildflower`: `luma-wildflower.js`, `meadow.py`, `meadow_parts.py`, `pack_wildflower.py`): a film rises out of the grass over
  a field at noon, then every hour has its own field and sky (`KINDS`: poppy, gold, cosmos, corn, daisy under the stars) crossfading on a fixed stage, its flowers
  growing up as the guest arrives; the day on a seed packet, the story on a herbarium sheet; corner = a dandelion the page blows away; reply = a flower per guest in a
  jam jar. Never tilt (`rotate`) a paper that has a `drop-shadow` filter: Chrome leaves out its words. Percent padding counts from the parent: use `var(--w)`.
  **Rosewater is built** (the rose on the lake; `rosewater`: `luma-rosewater.js`, `rose.py`, `rosewater_parts.py`, `pack_rosewater.py`): a film flies low over the lake while floating roses
  light and a bud as big as a house opens; then 72 pictures from one place (like Passage) go from the stars to a blue morning as the rose opens. Hours stand in the sky and lie mirrored in the
  water (`reflect()`); the day and the story are written on petals (lip, stretched middle, foot); reply = pull a petal per guest, tap it again to put it back. The sky follows the rose, not the
  clock. In an animated scene move the same mesh's points (`foreach_set`): swapping whole meshes crashed Blender. Dictionaries v=21, bridge v=37.
  **The Windows laptop's memory (RAM) flips bits now and then** (2026-12-28: a file read back damaged while the copy on disk was fine). So a test, lint or Blender run that fails for no
  reason: run it again before looking for a bug, and check that files are whole before a commit.
  **Owner: "why is everything dark can't we have
  stuff thats in the day": always offer daylight too.** `day()` in `bold_ideas.py` turns a night scene to noon (deep blue sky, one sun, white clouds).
  Palm Springs' opening film (a drive down the
  strip) is in. **Films:** `K.film` counts on the film's own clock (a timer cut openings short when a phone stalled); use `K.at(film, ms, fn)`, never
  `setTimeout`, for what happens during one. Never draw heavy canvases (neon glow) as a film starts: it
  held Palm Springs' up for two seconds. Draw them once it is over. The gates' corner object lifts away while words
  or something to tap are under it (`G.busy`). On this PC a full `vitest run` sometimes loses a process: use `--maxWorkers=4`. Nothing here has been checked on a real phone or in Safari.

- **2027-01-01 (Windows): the castle cut shorter, and five envelopes pictured.** The owner found the walk too long for an invitation and chose: **the orangery goes** (drinks move to the banquet) **and the front door is no stop of its own** (the gates film ends there and
  the doors open into the hall). Seven stops: hall, gallery (only with photos or a story), suite, chapel, banquet, ballroom, garden. Legs of about 5 s, half of today's; Reply and Details always on the screen (they jump to the garden and the hall); the gates film can be skipped
  and doesn't play again on a return. A room is left out with `skip-<room>` (`chateau_walk.py`, its first lines); pictures of the whole walk that still fit are linked in, so only the new doorway is rendered. Never delete the orangery's pictures.
  **The short walk is made** (same private address): `chateau_short.mjs` shows every rendered picture once at 60 a second, so twice as fast and nothing made up in between; the ballroom to the garden keeps its own pace (12.7 s). Gates to hall 15.5 s, then 5 to 6 s a leg.
  Page and test: `renders\walk-film\short\index.html`, `test-short.mjs <slowdown>`; files go up from `walk-film\page\short` (the only folder this chat may send). Envelopes wait: "leave the invitations for later go with the other stuff".
  The gates film is rendered whole: `renders\opening\gates-film.mp4` (names for show; join again without `names` for the page).
  **Five envelopes for the Celebration plan, for later; the owner chooses which is built first, and sees it whole before the other four** (`envelopes.py`, `renders\envelopes\sheet-full.jpg`): olive, vellum, royal blue, airmail, lace.
  **Luxe rooms for the planner, pictured (the owner chooses; build none before it):** the first three (marble star, painted rose, lit floor) were thrown out: "very AI, very colorful ... candy crush". Made again from photos of real
  receptions: **1 the lawn, 2 the stone barn, 3 the manor hall**, each by day and in the evening (`rooms.py -- <lawn|barn|hall> <day|evening> <out>`, 1 to 2 min each; `rooms_sheet.py` adds names and initials; `renders\luxe`).
  What makes them real: one plain floor, white, wood and green only, scanned surfaces at true size, soft light, AgX base contrast, nothing exactly straight. Floors, grass and trees came with `blender-library\more4.py` (CC0).
  **Owner, same day: no evening in the rooms; a preview to play with.** Made, outside the planner: `https://claude.ai/artifact/GCbjM7i56VxnzowL2ftELb` (source `rooms_play.html`; files in `renders\walk-film\page\rooms`).
  **Owner then: "add more stuff", and resizing "directly if u drag them".** So: no buttons for size or turning. What is chosen shows dots (pull an end and the table grows and takes chairs, the other end stays put) and a round arrow
  (turn); things are dragged in from the panel; 35 of them in six groups. Floors, stage, aisle and rugs are any width and depth, rows of chairs grow both ways. Keep this way of working when it goes into the planner.
  How: `room_pieces.py -- <room> day <out> floor|set|things|surfaces` (a set is a room's tables in every size, 2 to 4 min a sheet) lays everything out on one sheet a room; `pack_rooms.py` writes the sheets, blurred copies for the
  shadows (drawn by the page, so a piece can be turned on any floor) and `pieces.js` (where each lies). `rooms_play.html#test` opens `window.tf` for tests. A canvas one drags on needs `touchstart`/`touchmove` with `preventDefault`,
  or the browser swallows the tap after a quick flick. Rooms saved by the first version still open (`OLD`). The still room is kept as a ready picture (`layer`) and only what is held
  is drawn anew: 55 ms a frame became 7. A chosen table can become round, long, square or a top table
  (owner's wish): it keeps its guests, and chairs that find no place come back when it is changed back (`want`). Wait for what the owner says works before building it into the planner. Plan and prices: `docs/PLANNER-REVIEW.md`.
  **The short castle walk has its last doorway** (hall to suite, for couples without photos: `on-/back-hall-suite.mp4`, not on the private page yet). With the processor at a quarter of its speed: no picture dropped, either way.

- **2027-01-01 (Windows): seven planner fixes** (owner's pick from a full test of the planner). **The menu is the couple's own**: `design_data.menu`, written in `MenuWindow.tsx` (Guests, and the Replies sheet), read with
  `menuOf()`; `src/lib/menu.ts` names a dish (the demo's four are the only translated ones). **Every studio design asks for a dish per person** (`renderQuestions` in the bridge; Celebration and up, only once a menu is written): guest and
  plus-one go to `meal` / `plus_one_meal`, three or more people are counted in the note. A design that keeps its own count sets `form.dataset.party`; one whose fields lie on a paper marks it `data-tf-asks`. The bridge's style comes last, so a
  design's chosen chip needs `#rsvp-form .tf-chips .tf-chip[aria-pressed=true]` or `button.tf-chip`, or its words vanish. Bridge v=40, dictionaries v=23.
  **Families and who sits apart**: migration 0028 (`guests.household`, `guests.apart`), rules in `seating.ts`; `guestToRow` names the columns only once the database is known to have them. **Printed sheet**: `RoomPlan.tsx`, the room from above.
  **Phone bar**: Dashboard, Guests, +, Seating, Invitation; the rest under the +. **`<Modal guard>`** asks before closing once something was typed (`unsaved` for a window that knows). Arriving on the Invitation page scrolls nothing.
  Not checked on a real phone or in Safari.

- **2027-01-01 (Windows, evening): the four smaller planner points.** **Vendors:** four more kinds (cake, celebrant, jewellery, furniture hire) and "Something else…"; a kind is free text in the database, ours show translated (`vendorKinds`).
  **Payments** (`Payments.tsx`, on the Budget page): booked vendors' payments only, the next due first. **Guests on a phone:** the first 30, then "Show all".
  **The day, hour by hour** (`DayPlan.tsx`, Timeline's second tab; `src/lib/runSheet.ts`): who does what, for the couple and their vendors; send as a message or print with who to call (printing needs `exports`).
  Lives in `weddings.run_sheet` (migration 0029), **never in `design_data`: guests are sent all of that**. `weddingToRow` names the column only once the database is known to have it.
  A wedding's row is saved whole, so two people changing the day at the same moment: the last one wins. Not checked on a real phone or in Safari.

- **2026-12-31 (Windows, evening): merged, and the whole castle walk as a film.** The owner asked Claude to **merge finished pull requests itself from now on** (green, no conflicts,
  a merge commit; never a push to main, never the drafts #131, #170, #199). #207 (with #206) and #205 (In Bloom, 26 studio designs now) are merged. Work goes on in `feat/chateau-film` (#208).
  `chateau_walk.py -- <room>-tall <out> front p1296 s20`: the seven rooms before the ballroom, 2,204 pictures, one stop a room (`STOPS`, `legs()`), ending where `film` begins.
  The ballroom film looked soft on a phone: it was 810 across and a phone shows about 1,400. Films are now `p1296 s20` (`layers-film-tall-p1296`, `layers-front-tall-p1296`; `join tall <out> front p1296`).
  One Blender at a time at this size: two are no faster and fill the memory. If the run stopped, start the same commands again; finished pictures are skipped.

- **2026-12-31 (Windows, last): the invitation's design page is a wall and a showroom** (owner's choice of three). `DesignWall.tsx`: every design as a picture under five moods (`src/lib/designMoods.ts`), a tap
  opens it live over the whole screen with the couple's own names; it has its own preview copy (`?preview=1&try=1`, `luma.designTry`), so the planner's stage is left alone. **The 24 classic designs are no longer offered**;
  a couple who has one keeps it (`seedTemplates` and `tp13` stay for them). **The Red Thread is free** (`FREE_STUDIO`, plan "essential") and every new wedding starts on it; the demo shows Art Deco. Guests of a couple trying
  a design their plan lacks get The Red Thread (`guestDesign`), without photos, own song, questions or the note field on the free plan (`asSent`). A design's page says which one it is (`&design=`); a mismatch sends the guest to `/invite`.
  A new design also needs `wall-<id>.webp` in `public/landing` (480x800, the top of `inv-`) and a place in `designMoods.ts`. Bridge v=39.

- **2027-01-01 (Windows): the loading screen is the logo, its two O's filling with real gold, then the diamond shines** (owner's choice of four). It is `#boot` in `index.html`, up before any script and unseen
  for the first half second, so a fast page never shows it. `src/lib/loading.ts` (`busy`, `ready`) counts what is waited for; `lazyPage` calls it for every page, so a new page needs nothing. Black before the home page and
  in the dark planner; never on a guest's link (`theme.js` marks both). The two rings are `public/brand/ring-*.webp`, 20 KB together. Not checked on a real phone or in Safari.

- **2026-12-31 (Windows, last): the 404 page is an empty place at a set table** (owner's choice of three; on a phone the buttons stand on the card, in the middle). `NotFound.tsx` + `not-found.css`: `--sw`/`--sh` are the
  picture's drawn size, so the card's words and buttons stay on the card at any size. Pictures `public/images/empty-place-*.webp`, from Dinner on the Shore's renders. **The three loading screens shown (rings, knot, castle
  doors) were turned down: build none of them.**
  Three new ones are pictured, moving, in daylight (`art/blender/home/loading.py`, output `renders\loading`): the logo's own rings spin and settle as its two O's, two glasses
  fill and touch, a cake builds itself. **Owner: too long; "two rings that load and when finish loading the diamond shine", about a second.** Four of those in real gold: `ring_loader.py`
  (drawn, meet, turn, and the logo's O's), on nothing, so they lie on cream or black. **The owner chose the logo; built in #213.**
  **Emails, three looks shown (2027-01-01):** the letter (sliding out of an envelope: `art/blender/home/letter.py`), gold on black (the rings), a room in the castle (one a mail, in its colour). Pictures, words and the page
  that lays them out: `renders\mail` (`pics.py`, `mails.mjs`). **The owner chose the letter; built in #214:** `api/_lib/emails.ts` (`letter()` is the one page, `email()` the words of six, five languages),
  `supabase/templates` written from it by `node scripts/mail-templates.mjs`, picture `public/mail/letter.jpg` (`letter.py`, then `mail_picture.py`).
  Nothing sends the six yet (domain and provider first). Never put a guest's note, meal or allergies in one. Tried for real from abv.bg: it arrives whole, in Georgia. Gmail shows Georgia instead of our lettering; Apple Mail shows ours.

- **2027-01-01 (Windows, early): emails signed, the castle walk whole as films.** Every email goes back into an envelope closed with a wax seal, signed "With love, the Twofold family" (#215, merged). The signature is part of
  the picture, one a language (`public/mail/with-love-<lang>.jpg`; `seal.py`, `foot_picture.py`, `signature.py`), since mail apps swap our lettering for Georgia. **Never use padding in an email**: abv.bg's phone app strips it and the
  `<style>` block, so all spacing is empty cells and borders (a test checks). Sent for real to abv.bg and looked at in its web mail. The two Supabase templates still have to be pasted into the dashboard (GO-LIVE step 2).
  **Castle:** all 2,204 pictures before the ballroom are in and joined; `renders\walk-film` makes nine films on and nine back (`films.mjs`) and the page (`page\`, `test.mjs <slowdown>`), at the same private address as the ballroom test.
  An artifact holds 256 MiB in all, so the films back are smaller (crf 23, 9.4 Mbit; the big ones are in `page\big-back`). One picture missed in over 10,000 at a quarter of the speed. Phone shape only.
  Not tried on a real phone or in Safari. The owner said yes.
  **Gates, three pictured, waiting for the owner's choice** (`chateau_gates.py -- royal|roses|sun <renders\gate-ideas> [test] [open<degrees>]`, 1 to 4 min each; `choose-gates.jpg`): A golden gates on the drive, B a round gate in roses,
  C gates of golden rays standing in the lake, whose reflection makes the sun whole (recommended). Leaves are drawn from their hinge, so `open` swings them. **The owner chose A.**
  **The opening film** is `chateau_opening.py` (how to run it: its first lines; output `renders\opening`): 9 s from the gates to the last fountain, every drop on its own throw (`Water`), then spray laid over the change (`spray`)
  and 2.5 s up to the front door (`chateau_walk.py -- porch-tall <out> arrive`), ending on the walk's first picture. 60 rendered pictures a second, nothing in between. A rough one is made; the full one (`p1296 s20`, about 2 hours) waits for the owner's yes.
  One Blender at a time here too: three at once took ten times as long a picture. Gold over water turns green and polished slabs mirror a small castle: see `pale` and `paving`. The film adds about 20 MB, and the walk's page is 2 MB under its limit: make room first.
  The front door's roof railing hung in the air (the owner saw its shadows as dashes): it stands on stone now, and the walk's first 58 pictures, `on-0` and `back-0` are made again.

- **2026-12-31 (Windows, late): the dark planner ("black silk", the owner's choice of three) is built.** Colours live in `src/theme.css`, named by job, light and dark; `src/lib/theme.ts` puts `data-theme="dark"` on
  `<html>` on `/planner` and `/demo` only; `public/theme.js` does the same before the first paint (change both together). Switch in the account menu, light until chosen. No hand-written colours in the planner:
  `theme.test.tsx` checks, and measures contrast. See the end of DESIGN.md. The light planner was compared dot by dot, before and after. Fixed on the way: "Let's set the date" had a button with no fill and a cut-off
  currency line. The cookie policy lists the saved choice (one new line: show the lawyer). Not checked on a real phone or in Safari.

- **2026-12-31 (Windows, night): the plan to the launch is `docs/LAUNCH-PLAN.md`** (the owner's list: help for customers, cookies and privacy, emails, loading screen, 404,
  dark mode, last fixes, marketing with agents; what to buy; how many people the site takes). Domain around 8 January. The cookie note is a bar across a computer's screen and says nothing about tracking.
  Stripe prices make themselves at the first checkout: nobody types them in.

- **2026-12-31 (Windows, later): the seating room grows with the wedding.** `src/lib/floor.ts` owns sizes and places: `roomSize` (the floor at 100%, from what
  stands on it, the same on every screen, never under 1200x860), `objectIn` (a stage keeps its size as the room grows), `freeSpot`/`newTables` (rows of the couple's own first; never on a
  table, stage or bar). Places are still saved in % of the floor. `SeatingRoom.tsx` is the window on it: scroll, drag the empty floor (`data-floor`), buttons, two fingers, Ctrl+wheel, "Whole room".
  Zoom changes the floor's drawn size, never a CSS transform on it, or dropped tables land wrong. Below `FAR` chairs are dots. "19 chairs short · Add 3 tables" sits under the title.
  The demo has 14 tables (104 guest chairs for 101 coming). Tested to 234 chairs, laptop and phone sizes in Chrome; not on a real phone. After a change here retake `plan-shots.mjs`.
  **The garden is rendered again** with the veil that ends round on the train; the ballroom film at the same address has it. Never hide the invitation's toolbar while its guide is open (Share must stay in reach).

- **2026-12-31 (Windows): the ballroom as a film, sharper home pictures, the whole planner tried and fixed.**
  **Ballroom:** the owner picked "it carries you" but still saw stutters, so the walk from the ballroom to the fireworks is now one real film with its own
  picture for every 60th of a second (`chateau_walk.py`: `REEL`, `reel()`, `join <shape> <out> film`), played by a swipe, and a reversed copy to go back (13 MB each).
  Source `renders\ballroom-test\v3`, same private address as before. No dropped pictures in Chrome, even at a quarter of the speed; not tried on a real phone. **Other rooms only once the owner likes this one.**
  **Home pictures are webp now:** `inv-`, `wide-`, `thumb-<id>.webp` (`scripts/landing-shots.mjs [wide]`), `plan-shots.mjs` (small screens on purpose, so words stay readable; retake after planner changes),
  `phone.webp` from `phone.py`, `suite.webp` from `chateau.py -- look-suite-wide <out> 24 big`.
  **Saving (real accounts):** a plus-one added with their host keeps the link (`normalize` maps each old id once); a row put back by Undo is sent as new (the database refused it); a row edited and quickly
  deleted stays deleted; tables are saved before guests. **Undo:** `toast(..., { label, run })` with `putBack()` in `storeData.ts`; every removal has it.
  **Seating rules live in `src/lib/seating.ts`** (`chairs`, `freeChairs`, `seatGuests`): never set `table`/`seat` by hand; guests who can't come take no chair. `roomLayout(..., held)` leaves a dropped table where it was put.
  Bare days ("2027-01-03") are formatted in UTC (`format.ts`); never turn them into a moment first. Timeline steps, gifts and guests open to be edited; steps move by their handle only, so a finger can scroll.
  Ideas not built: Seating and Invitation in the phone's bottom bar, a shorter guest list on a phone, groups/households, budget due dates.

- **Owner's wishes, 2026-12-27.**
  **Now, for every design:** the reply form and the top row must not look "so AI and flat". Each is an object from that
  invitation's own world, never a boxed form and an "A & B / Reply" bar.
  **Art Deco is done and is the example** (`deco.js`, `deco.css`; `art/blender/invitations/deco_doors.py`, `deco_parts.py`):
  brass lift doors slide open (film) onto an ivory stepped hall, names inlaid in gold; the reply is the lift's brass
  panel (call buttons for yes and no, a floor dial for how many, lamps for the extra questions); the top row is a marble
  beam with a floor dial whose hand follows the page and drops a directory board. Real fields stay underneath, so
  the bridge, keyboards and screen readers still work. `luma-refine.css` clears field backgrounds with !important:
  start selectors with `.dc #rsvp-form`. Its AI-made pictures are gone.
  **Red Thread, Inscription, Liquid Gold and Mirror Palace keep today's replies and top rows** (owner, after seeing pictures:
  "i don't want them to look so identical"). The mistake to avoid: one layout (heading, name, two round buttons, a row of
  six, a note, send) dressed four ways. Each design must work in its own way. Show a picture before building.
  **Picture House, All In and The Crossing are done** (whole pages; owner: "not only the RSVP form, everything"): from now on
  rebuild the whole invitation each time. The owner found the first pictures "very basic, not realistic, very pixarty": use
  real scanned props, a low camera and one warm lamp in a dark room, never a flat view from above.
  **All of them are remade now** (Celestial, Riviera, Amalfi, Palm Springs, The Tide, Palm Shadow: next entry). Orange Grove is a book: leave it.
  **Later, only once all the current invitations are remade, new designs:** Heaven / angels / paradise; flowers / gardens;
  a wedding venue; slots / casino (All In already has the playing cards, so this one is the slot machine itself: reels
  that spin and land on the names and the date); plus other original ideas of ours.

- **2026-12-27 (Windows), `feat/blender-invitations`: the last six rebuilt whole.** All from `public/designs/_shared/kit.js`
  (`window.Kit`, v=3: details, calendar, openings, films, menu, reply; read it before starting a new design) plus one own script and
  stylesheet each. Scenes and packers: `art/blender/invitations/README.md`. Dictionaries v=15, bridge v=31.
  **Palm Shadow** (`luma-shadow.js`): the names fall as shadow in a window of late sun; the hours on a sundial; reply = opening shutters.
  **Celestial** (`luma-night.js`, `sky.js`): an observatory's shutters part on the real sky of their date (moon phase, constellations,
  showers computed); hours = star trails, 15 degrees an hour; reply = bringing a star into focus. Top row: the moon.
  **Palm Springs** (`luma-springs.js`, `_shared/neon.js`): a motel at blue hour, the names bent in neon (any alphabet); doors open for the
  hours; reply = a key off the rack per guest, then the bell; a no lights the NO of NO VACANCY.
  **The Tide** (`luma-tide.js`, `_shared/sand.js`): the names written in wet sand, a wave comes and leaves them.
  **Riviera** (`luma-trip.js`): a suitcase opens above the sea, the names on the poster in its lid; ticket, postcard, passport stamps, slides;
  reply = a case per guest. Top row: a split-flap departures board. **Amalfi** (`luma-lemons.js`): down through lemon branches to a painted
  plate with the names; the day on a bottle's label; tiles; a menu; reply = a plate per guest with their name painted on. Top row: a street sign.
  Where a name goes in a render is a quad in the design's script (`TABLE`, `CASE`, `LABEL`...), printed by the scene as JSON: if a camera moves,
  copy the new numbers. Their link pictures come from `link_pictures.py` (a calm place kept for the names; `lift` in
  `previewImage.ts` moves the words up).
  A film's still is packed from the PNG, never the JPG beside it (darker: the picture dims as the film ends). A script that writes letters must do nothing while the names are still empty (fonts can be ready first). A kit design with `tracks` runs its own music button. **Fixed on the way:** couples' "Things you might ask" were
  silently dropped by Red Thread, All In, The Picture House, The Crossing, Orange Grove and Glasshouse; the bridge shows them now.
  Not checked on a real phone or in Safari.

- **2026-12-27 (Windows), `feat/blender-invitations`: The Picture House, All In and The Crossing rebuilt whole.**
  **The Picture House** (`public/designs/cinema`; `art/blender/invitations/cinema_grand.py`, `cinema_parts.py`): one unbroken
  6 s shot through a gilded theatre (projector, beam and dust, chandelier, curtain) into the screen, where the names are real
  letters in light; a hero photo is thrown on the same screen; the credits roll there too. The rest as built before: 35 mm film
  over a light table, a poster in a brass case, a letter board, tickets from a slot (one per guest; a no is a rain check), a lit
  marquee whose words follow the page.
  **All In** (`all-in`; `all_in.py`): a private table at night, the couple as Queen and King standing against the chips (names
  placed on the cards by their corners, `CARDS` in `design.js`), the schedule as a hand of cards, the reply = push your chips
  over the line (one chip per guest). Top row: the table's rail with a dealer's button that travels along it.
  **The Crossing** (`map`; `crossing.py`, standalone: `crossing.js`, no shared engine): a captain's desk by lantern light, a
  compass whose lid opens, the names written on the chart (`SEA` in `crossing.js` is where the chart's open sea lands in each
  render; it changes if the camera does). Top row: a brass compass whose needle swings to each section. Reply: the guest's
  name on a letter, a yes is the seal pressed in wax, a no is "I must stay ashore".
  All AI-made pictures of these three are gone, and their old files. Dictionaries v=13. The Picture House had lost its music
  button in the earlier rebuild: a design whose catalogue entry has `tracks` needs `#bg-music-audio` and `#music-toggle-btn`.
  `#tf-asks` is `display:contents`: measure `.tf-ask`, not it. Not checked on a real phone or in Safari.

- **2026-12-27 (Windows), `feat/blender-invitations` (on top of `feat/full-sample-wedding` and the Blender branch):
  Liquid Gold and Mirror Palace rebuilt around Blender objects.** Owner: no photos until ElevenLabs is paid for;
  "use the blender stuff to improve the invitations". Scripts in `art/blender/invitations/` (README there).
  **Liquid Gold:** the couple's own initials cast in molten gold (A-Z and &, 20 frames each, played by `cast.js`:
  they well up as the opening, then the light drifts over them), the date in gold figures, two pools running into
  one for "Two become one". With a hero photo the letters rise in the opening and give way to it. A name that
  doesn't start with A-Z (Cyrillic, say) has no cast letter: the names stay large.
  The "rising lines" show only when the couple wrote them. **Mirror Palace:** the opening is a 3.5 s film (tall and
  wide) of two mirrored doors opening on a candlelit hall of mirrors, names on the doors; its last frame is the
  first screen's ground when there is no photo. A phone that refuses to play it goes straight in. Both designs'
  AI-made pictures (`pour.jpg`, `glass.jpg`) are gone, and their shared-link crops in `public/og/bg` are new.
  **Then the owner found Liquid Gold "pretty black and empty"**: its opening is now a pour (`LGCast.flood`,
  `assets/flow/`): gold runs down the screen in streams, covers it, tears open, their initials rise in the hole, and
  the pools left at the edges keep moving (a 3 s loop). Rivers of gold between the sections, gold beads on the hours,
  a melted frame round the reply, the pools again at the end. Everyone gets the pour, names without cast letters too;
  with a photo it plays first and then gives way. A phone that refuses the film gets the still pools and the letters.
  A clipped or fully masked element never counts as in view: observe its wrapper (`.river`).
  **Sharper gold** (owner: "a bit pixelised"): every gold piece rendered again at twice the detail; drips end round
  (`drop()` in `cast_gold.py` solves the liquid's own shape), and the closed sheet's ripples are shallow (`SHEET` in
  `gold_flow.py`; deep ones turn into dark eyes).
  **Inscription:** marble slab, laurel shade, wreath and garland from Blender; `_shared/carve.js` cuts the couple's real
  letters in the browser (any alphabet, WebGL; without it the CSS lettering stays), chips fly, then gold leaf. Reliefs beside
  the sections, the day in Roman numerals, and the guest's name cut and gilded after replying.
  **Red Thread:** a silk cord rendered in Blender laid along the page's own path (`thread.js`), pulled by two gold needles as
  the guest scrolls, through a gold ring; opening = a film of two cords tying a knot, again after a yes; names, "You and
  Me", RSVP and the guest's name embroidered (`carve.js`, style 'stitch'); sewn pictures from `_shared/motifs.js`, which
  Inscription carves as reliefs. A new picture goes in `motifs.js` (`carved-and-sewn.test.ts` checks it fits its frame).
  The AI-made `stone.jpg` and `thread.jpg` are gone. In the editor the names stay plain letters so they can be typed in.
  Not checked on a real phone or in Safari. Still possible: cast Cyrillic letters for Liquid Gold.

- **2026-12-27 (Windows), `feat/full-sample-wedding`: the gallery's sample couple has a whole wedding**, and the
  faults it uncovered. `sampleDetails()` in `src/lib/sampleInvitation.ts` (story, five moments, dress code, reply-by,
  two questions, Good to know, registry), words `sw.*` in all five languages. **No photos on purpose**:
  `public/images/{couple,hands,venue}.jpg` are AI-made and the owner wants no AI imagery; the owner chooses the source.
  Fixed for real couples too: The Picture House said "Kindly reply by" with no date, and rolled its credits
  through a black screen before and after; Mirror Palace without photos is laid out for words (`.no-photo`, set in its
  `luma.js`); the bridge's `readable()` keeps "Made with Twofold", Good to know and the registry legible
  (invisible on Art Deco and Palm Shadow, navy on brown on The Crossing); a story without a photo no longer shows a
  tile of initials (Celestial, Amalfi, Art Deco, Red Thread); **Liquid Gold's reply section is `#s-rsvp`**, so closing
  replies never hid its form: the bridge now finds it by the form (`replySection()`). Bridge v=29; gallery pictures
  retaken. Agreed next, not started: replies that belong to each design (Celestial's star first), then rebuild
  Liquid Gold, Mirror Palace, Inscription and Red Thread around real objects.

- **2026-12-27 (Windows, local session), branch `claude/optimistic-lamport-jv1zpv`: Blender stills fixed, clips wait
  for the owner's yes.** Orange Grove's spine now matches the cover (`renders\orange-grove\book.png`, `book-names.png`).
  The five concepts have new stills in `Desktop\Work\renders\v2` (before/after pictures: `*-ba.jpg`), using the
  CC0 library through `scanned()` in `art/blender/concepts/common.py`. Fixed: Two Forms' nub and floor; The Proof's
  small lines (inked now) and brown foil; The Envelope's flap (opens flat under the card; no collisions on any of
  the 96 frames); the Doors' white room, unreadable card and flutes (carved now); The Campaign's overlapping & and
  cut B. **The old clips in `renders\*.mp4` still show the old versions: render new ones only once the owner
  approves the stills**, started with `Win32_Process.Create`. Four materials in `art/blender/materials/liquids.py`
  (liquid gold, champagne, glass, pearl), stills in `renders\materials`. Lessons in `art/blender/concepts/README.md`.
  Known leftovers: the book's short gold rule breaks into dashes; the Doors lost their pool of light on the
  floor (dark marble reflects it instead).

- **2026-12-26 (Windows), `feat/in-bloom`: In Bloom, a new Luxe studio design** by the Orange Grove method
  (owner: "the same quality if not better"). One work: Redouté's *Choix des plus belles fleurs* (Paris 1827,
  Missouri Botanical Garden copy via BHL / Internet Archive `mobot31753000795820`, public domain). The
  object is a *livraison*: the printed pink wrapper (its own border kept, title cleared, library stamp
  removed) with the couple's names set in fat Bodoni where "REDOUTÉ" was. A tap lifts the cover; loose
  sheets lie on the wrapper's inside and slide off the stack to the left (drag, tap the edge, arrow keys;
  a swipe right brings one back, on the first sheet closes the cover). Three peony plates are split into a
  proof plus colour washes and print themselves in as they are reached; their captions are written by
  hand: pink "Ana & Boris / June 12, 2027", red "Will you come? / by May 1", white "Thank you, <guest>"
  after a reply. Sheets: plate, title, Of the Day, Good to Know, plate, Your Answer, At Table, thanks
  plate, Finis. Empty day/know sheets are left out; with replies closed the red plate, reply and thanks
  are left out. Files: `public/designs/in-bloom/` (`luma-bloom.js`, `bloom.css`, `assets/`); the image
  scripts are not in the repo (scratch). Second in `FIRST`, in `OPENS_ON_TAP` (shown from its cover).
  Link preview: `in-bloom` look (card on the two plates). Dictionaries v=12, bridge v=29.
  Not checked: Safari/iOS and the sounds on a phone speaker.

- **2026-12-26 (Windows), `feat/gallery-review`: the gallery on a phone, and which designs it leads with.**
  The owner found the phone in the gallery "too zoomed out" and the first seven "the most basic ones".
  The phone frame was 270px wide on any phone (live page laid out at 252px, its picture shrunk to 65%).
  On a phone it is now `min(340px, 100vw - 36px)`. The live page is laid out at 390px, like its
  picture (`PHONE_W`), and scaled to the screen (`--s`, set by a ResizeObserver), so no design is
  squeezed below a real phone's width. Desktop looks the same. `FIRST` is now Orange Grove, Palm Springs, Celestial,
  All In, Picture House, Palm Shadow, The Crossing, Riviera, The Tide; "See all" adds Amalfi, Art Deco,
  Red Thread, Mirror Palace, Liquid Gold and Inscription. Review (every design scrolled through at
  390px), against the owner's "real objects" bar: weakest are **Liquid Gold** (brown gradient washes,
  a story of spaced capitals), **Mirror Palace** (on a phone, whole screens of empty black and
  drawn arches), **Red Thread** (a drawn line on flat cream) and **Inscription** (flat marble, red
  capitals, a plain form). Not retired: the owner decides. Most designs' reply forms are the same
  plain boxed form, the weakest part of nearly all of them. The gallery shows designs with their
  opening skipped (`&quiet=1`), except Orange Grove.

- **2026-12-26 (cloud session with the laptop), Orange Grove's book in Blender; carry on in a local session.**
  `art/blender/orange-grove/book.py` fixed and rendered at 1080 x 1920 on the RTX 2070, 30 s each:
  `Desktop\Work\renders\orange-grove\book.png` and `book-names.png`. **Not looked at yet** (the laptop
  disconnected): check the desk is dark walnut, the spine tan, the gold crisp. Work on branch
  `claude/optimistic-lamport-jv1zpv`. **The laptop's clone has the same `book.py` edits uncommitted**: fetch,
  check that `git diff origin/claude/optimistic-lamport-jv1zpv -- art/blender/orange-grove/book.py` is empty,
  and only then drop the local copy and fast-forward.
  Free library in `Desktop\Work\blender-library` (not in git, 548 MB, 40 assets, all CC0 from Poly Haven and
  ambientCG, listed in `SOURCES.txt`; `download.py` fetches more): leather, paper, marble, onyx, travertine,
  walnut, velvet, satin, linen, gold and foil, six studio/room lights, brass candleholders, vases, a marble
  bust, a frame, a chandelier, a pomegranate, branches. Tried so far: black walnut and `studio_small_09` on
  the book, neither better than what it had. Next: use the paper, foil, marble and satin in the five
  concepts (their faults are listed below) and the new invitation; make liquid gold, champagne, glass and
  pearl as Blender materials (Mantaflow is built in). Sketchfab, Blend Swap, BlenderKit and FLIP Fluids need a
  licence check or an account: ask the owner first.

- **2026-12-26 (cloud session), Blender concepts:** five openings built as scripts in
  `art/blender/concepts/` (README: how to render on the laptop's RTX 2070): The Proof (letterpress in
  raking light), Two Forms (two bronze half-rings whose shadows join into one ring), The Gallery Doors,
  The Envelope (on black silk), The Campaign (brass initials, editorial), plus the wax seal and a
  "seal sets" loader. Compared on a private artifact page; recommendation: Two Forms as the signature
  opening, The Proof as the paper every invitation lands on, The Envelope as the familiar choice.
  The owner hasn't chosen yet. Remote Control from a cloud session to the laptop didn't work
  (folder "Work" listed but `not_available`, even after updating the app): run a session on the laptop.
  **Then (cloud session with the laptop attached, same day):** it works once the laptop's Claude app
  has Settings → Claude Code → Remote Control → "Let cloud sessions use this computer" on. Rendered at
  1080 × 1350 (stills 256 samples, clips 64) into `Desktop\Work\renders` (not in git): Two Forms 896 s
  (before the speed fix), The Proof 312 s, The Envelope 419 s, The Gallery Doors 515 s, The Campaign 350 s. Speed fix in `common.py`: persistent data
  and GPU denoising, 12 s to 5.3 s a frame, same pixels. Seen: no noise or fireflies; **The Envelope's
  flap passes through the card** around frames 60–80 (it stops at 42° and stays raised); a bronze nub on
  Two Forms' back block; The Proof's two small lines break up in the paper grain; the Doors room blows out
  to white haze once open (final card barely readable) and the doors' fluting never shows; in The
  Campaign the & stands into the A's right foot and the B is cut at the frame's right edge in the clip. Renders started from
  the Claude app die when the laptop's connection drops: start them with `Win32_Process.Create`, and
  install the packages with `pip --target` (a `--user` install from the app goes to its private AppData).
  The laptop dropped the connection often while rendering; reading the full-size PNGs seemed to set it off
  (small JPEG contact sheets didn't).

- **2026-12-26: Blender plan** in `docs/BLENDER.md` (owner's go-ahead): render real objects (wax, paper,
  foil, silk) on the Windows laptop (MSI GP65, RTX 2070 8 GB) through the `blender-mcp` connector. Not set up
  yet. First test: a wax seal still, then its crack-open clip, judged on a phone next to Orange Grove.

- **2026-12-26 (Windows), `fix/flaky-tests`: three tests that failed only in the full run.**
  `luma-bridge.test.ts`: every `boot()` runs a fresh copy of the bridge and the old copies lived on,
  so a quiet preview's 2.5 s fallback `show()` skipped a later test's opening, and fired after
  teardown ("document is not defined"). Each copy now gets its own timers and observers, its window
  listeners are noted, and all are stopped in `afterEach`. Write new bridge tests through `boot()`.
  `sync.test.tsx`: the store never clears its save debounce/retries on unmount (in the app it never
  unmounts), so one test's provider saved into the next test's mocks (9 calls). The file now runs on
  fake timers and drops what's left after each test. `Auth.test.tsx`: the clock is pinned
  (2026-12-26), since the walk to 18 Sept 2027 changed daily and would fail after that day; and
  `calendarNames()` in `WeddingDayPicker.tsx` is cached per language. It built 19
  `Intl.DateTimeFormat`s per day cell, about 65 ms per month in the tests.

- **2026-12-26 (Windows), `feat/design-gallery`: a new home page opening and design gallery** (owner's
  choices "4C" and "A2"). Opening (`Hero` in `Landing.tsx`): no card, the gold-foil headline straight
  on the silk rings photo; on a phone the rings come first, the words under them. The folded card
  (`FoldHero`) is gone. Gallery (`DesignGallery`, `#invitations`): one design live in a phone frame
  (iframe, `prepareSample()` in `src/lib/sampleInvitation.ts`), the visitor's typed names reload it
  after 600 ms, little named cards to pick, a backdrop blurred from the design's picture. Order is
  best-looking first (`FIRST`: celestial, amalfi, palm-springs, riviera, palm-shadow, art-deco,
  all-in), "See all" adds the rest of `GALLERY` (no retired designs). A new design needs
  `public/landing/inv-<id>.jpg` (`node scripts/landing-shots.mjs`, site running on :5180) and
  `ld.shelf.<id>` in five languages; `sampleInvitation.test.ts` checks. The planner demo moved under
  the gallery (`Together`). Orange Grove took Riviera's place in `FIRST` (owner, same day); it is shown from
  its closed leather cover, not skipped past it (`OPENS_ON_TAP` in `sampleInvitation.ts`), so a visitor taps
  the book open inside the phone.
- **2026-12-26 (Windows), `feat/orange-grove`: Orange Grove, a new Luxe studio design**, made by the
  "one real object" method (the owner loved the prototype; draft #199 is its preview, not for merging).
  Everything comes from one book, Volkamer's Hesperidum (Nuremberg 1714, Bavarian State Library,
  Public Domain Mark): a leather book with the names tooled in gold and "for <guest>" from their link;
  it opens (creak, thud and page rustle synthesised in the browser), the plate colours itself in wash by
  wash and the names are written on its ribbon, then the pages turn (paper peels from the corner on a
  phone; a wide screen shows spreads). Pages: title, Of the Day (schedule), Good to Know (stays,
  travel, children, gifts + registry, dress code), Your Answer, At Table (dietary, a song, and the
  bridge's drinks/transfer questions), a wreath that writes "Thank you, <name>", calendar file, Finis.
  An empty page is left out of the book; with replies closed the book ends on Finis. The song is sent
  in the note ("Song: …"); extra guests' names as `plusone_name`. Files: `public/designs/orange-grove/`
  (`luma-orange.js` draws and binds; the bridge's own Good-to-know/registry sections are switched off
  for it, the credit is moved into the last page's colophon). `book` pages need `touch-action: pan-y`
  or the browser takes sideways swipes. Two own lines (`request`, `follow`) with English fallbacks.
  Link preview: `orange-grove` look (leather crop, EB Garamond upright, new TTFs). Dictionaries v=11,
  bridge v=28. The timed-opening test now reads every script in a design's folder.
  Not checked: Safari/iOS (no WebKit here) and how the sounds sound on a phone speaker.


- **2026-12-20 (Windows), `feat/guest-details`: extra reply questions and "Good to know", on every
  design.** Both live in `invitation_config.design_data` (`questions`, `goodToKnow`; shared code in
  `api/_lib/guestDetails.ts`). Questions (drinks, transfer, allergies; plan feature `rsvpDetails`) are
  switched on in the Replies sheet; answers go to `rsvps.details` (migration 0027, new last argument
  `p_details` on `submit_rsvp_verified`); totals for the caterer and the driver on the replies page
  (`src/lib/replyDetails.ts`). "Good to know" (stays, travel, children, gifts) is written in the
  Wording sheet, on every plan. Classic designs: `src/components/GuestDetails.tsx`. Studio designs: the bridge
  (`renderQuestions`, `renderGoodToKnow`) borrows the classes of the form's own note and attendance
  fields, so a new design needs `[name="attending"]` and `[name="notes"]` inside a `.field`-like
  wrapper; a design with its own `[name="dietary"]` isn't given a second allergies line. Bridge v=27,
  dictionaries v=10. Same PR: "added to the list" never saved (the planner upserted `rsvps`, which has
  no insert policy on purpose); it now updates the row. The privacy policy needs the lawyer:
  `docs/legal-drafts/reply-details-privacy.md`. Ideas came from tuchka.studio; not built: dress-code
  swatches, a language switch for guests, Bulgarian, a design gallery on the home page.

- **2026-12-19 (Windows):** #193 merged. Then **timed openings wait for the page to show** in Cinema,
  Liquid Gold, Red Thread and Glasshouse (the #111 rule; they ran while `html.luma-loading` hid the
  page). Guests never saw Liquid Gold's opening at all: the core's `resetEnvelopeIntroInstant` skipped
  it as their details arrived. Openings don't start on the closed/missing message page, and Skip is
  final. `studio-design-pages.test.ts` checks the six designs with a timed opening: add a new one to
  its list. The other designs wait for a tap or start after the reveal. To test: serve `public/` with
  `/api/invitation` answering 4 s late; GSAP openings stand still in the in-app browser (2 frames in
  1.5 s), so call `gsap.ticker.tick()` on a timer.
  Merged as #194. Then **The Glasshouse is retired** (owner's choice): `retired: true` in
  `studioDesigns.ts` takes a design out of the planner's choice (`designsFor`); a couple who already
  has it keeps it, and their guests still see it. Never delete a retired design's files, look or lines.
  (#195, merged.) Then **Plaster is retired** the same way; its remake is still wanted (see below).
  Then the first TWOFOLD trademark search: `docs/TRADEMARK-SEARCH.md` (EU: no identical mark, a lawyer
  should look at "twofoldsweet"; UK not clear; twofold.eu is taken, twofold.wedding was free).
- **2026-12-12 (Windows):** #185 the studio designs' planner lines (descriptions, fields, hints,
  examples, choices, track names) and the in-place editor's labels follow the couple's language.
  Bridge v=23, design dictionaries v=9. `polish/all-designs` was already deleted.
  Then (design audit "Do first" 2 and 4): guest footers show the wedding's town
  (`data-tf-place`, filled by the bridge's `renderPlace`), never the design's name; Liquid Gold's
  monogram/Menu get a dark band; All In's names clear the Ace on a phone (`--names-overlap`) and
  the Ace shows a heart without a photo; Art Deco hides its empty photo frame; The Crossing never
  breaks a name mid-word on the cover. No mirrored labels found on The Crossing. Bridge v=24.
  Then (audit "Do first" 3): **no guest text under 12px.** The bridge (`floorText`) raises any
  element with its own text under 12px to 12px when the page shows, for nodes added later, and
  again on resize. Lettering that belongs to a drawing is marked `data-tf-art` and left alone
  (The Crossing's chart cover, All In's playing cards); a new design with drawn lettering needs
  the same. Inscription's and Plaster's menus, Cinema's opening and call sheet were tightened to
  fit. Bridge v=25.
  Then (audit "Do first" 1): **the shared link's picture is the couple's own.** `/invite` sets
  `og:image` to `/api/invite-image?slug=…&v=<hash of what's drawn>` (by the wedding, never the
  guest's token); the function draws names, day and place in the design's look with satori
  (layout to SVG) + @resvg/resvg-wasm (pixels) + jpeg-js, well under WhatsApp's ~300 KB. Not
  @vercel/og: it is ESM-only and Vercel's runtime won't `require()` it (ERR_REQUIRE_ESM).
  The wasm files are listed in `vercel.json` `functions.includeFiles`. resvg ignores satori's
  `rgba()` gradient stops, so each design's darkening is baked into its crop (ffmpeg), not drawn.
  Looks live in `api/_lib/previewImage.ts`
  (`STUDIO_LOOKS`; `CLASSIC` must match `seedTemplates`, a test checks). It reads TTF copies of
  the design fonts in `public/og/fonts` and 1200x630 crops in `public/og/bg`: a new studio design
  needs a look, a crop and its fonts converted (fontTools, from the woff2). `?sample=<design>`
  draws a made-up couple. A design the plan lacks is drawn as the free one, like the guest page.
  Then (#190): the Share sheet shows the link's picture (`/api/invite-image?wedding=<id>` with the
  couple's sign-in; RLS limits it to members; `private, no-store`), drawn again 1.5 s after a
  change; cloud weddings only. Red Thread and Amalfi no longer show an empty photo box when there
  is no photo (audit pattern done). `.claude/launch.json` has "app-dev" (vite with the `/api`
  functions on :5180) for local checks; it is not committed.
  Then (#191): Celestial's display lines are Cormorant Garamond Light (upright, 300), Italiana
  removed from `_shared/fonts`; no design uses it now.
  Then (#192): **dates follow the couple's locale everywhere.** The bridge gives
  `twofoldText.numeric(iso, sep, shortYear)` and `.parts(iso)` (two-digit numerals in the locale's
  order: 06 · 12 · 2027 for en-US). A design never builds "12 June" or "12 · 06" by hand: words go
  through `T.date`, numerals through `T.numeric`; spelled-out English ("the twelfth of June") is
  fine. Liquid Gold, Mirror Palace and Map no longer print the reply-by date as 2027-05-01.
  Bridge v=26.
  Then (#193): fonts. Each design downloads only the faces it uses (measure with
  `document.fonts` per page: Chrome's resource list replays cached fonts from earlier pages and
  overstates it). Amalfi no longer loads Cormorant for one line, Art Deco no longer loads Cinzel
  for its menu initials; FAQ answers and the menu's & in Amalfi, Art Deco and Celestial use the
  design's own faces, not the unshipped Plus Jakarta Sans or Georgia.
  **Node 22 is now installed on the Windows PC** (winget, user scope): `npm ci`, tests and
  builds run locally; open a new terminal for it to be on PATH.

- **2026-12-09 (Windows), all merged:**
  - #171: `first_rsvp` is now tracked.
  - #172: the designs' CREDITS.txt say Twofold.
  - #173: a joined partner can be removed (migration 0026 `remove_partner()`, owner only; pgTAP block23; `InvitePartner.tsx`).
  - #174: the planner's mesh layer is `inset: 0`, the likely cause of the dashboard being wider than an iPhone after zooming out. **Still to check:** pinch out on a real iPhone.
  - #175, #176, #178-#183: **all 16 studio designs speak fr/de/es/it** (#177 closed when its base branch was deleted; #180 replaced it).
- **How design translation works:**
  - A design opts in with `<meta name="twofold-text" content="fr de es it">`. Without it, the design stays English, so it never shows mixed languages.
  - `toInvitationData` passes `locale`. `luma-bridge.js` loads `_shared/i18n/<lang>.js` (one dictionary keyed by the exact English line) and swaps text nodes and labels as they appear (MutationObserver).
  - Exempt from swapping: the couple's names, `.tf-editable`/contenteditable, textareas, and the registry list.
  - `window.twofoldText` gives `{lang, t(line, vars), date(iso, opts)}`.
  - Lines a design builds itself go through `T.t('… {token} …')` before any `toUpperCase()`.
  - A title split across an `<em>` gets `data-tf-whole`; in the translation, `*…*` marks the em.
  - Designs that spell dates in words ("the twelfth of June", "four o'clock") use the formatted date and numeric times in other languages, switched at draw time (`localise()`), since the language arrives with the data.
  - Add lines with `python scripts/design-text-add.py batch.json` (`{"section", "lines": {en: {fr,de,es,it}}}`). `src/lib/design-text.test.ts` checks keys, `{tokens}` and non-empty values.
  - **Bump the dictionaries' `?v=` in `loadDict` (now 8)** when they change, `luma-bridge.js?v=` in all 16 designs (now 22), and the design's own script `?v=`.
- Plaster remake: three new directions were built and rejected ("they look like shit"). Parked until the owner has ElevenLabs credits; #170 and #131 stay drafts, not for merging.
- On 2026-12-09, right after a deploy, the live demo showed the error screen for about 30 s (the edge served stale HTML). It cleared without action; if it recurs, wait a minute before debugging.

- **2026-12-08 (Windows), all merged:** #157 founding prices charged at checkout (migration 0025:
  `purchases.founding`, `founding_status()`; the server decides, Stripe lookup keys
  `luma_v2_founding_*`, which the owner must create in Stripe; a founding couple keeps the founding
  upgrade difference); #158 landing page, 404 and error screen translated (`ld.*`, `pl.*`, `nf.*`,
  `er.*`, in the browser's language); #159 server errors carry a `code`, shown translated
  (`srv.<code>`, `errorText()`); #160 the WhatsApp link preview in the couple's language;
  #161-#164 the 1,000-line files split (`Checkout.tsx`, `Onboarding.tsx`, `InviteArt.tsx`,
  `LivePreview.tsx`, `ShareCard.tsx`, `RsvpTracker.tsx`, `LuxeStudio.tsx`, `ImportDesigns.tsx`,
  `SeatingParts.tsx`, `storeData.ts`, `hooks.ts`; `usePrefersReducedMotion`/`useCountUp`/
  `useMediaQuery` now come from `lib/hooks`, and tests mock them there); #165 `RATE_LIMIT_HASH_KEY`
  (optional; owner to set in Vercel, GO-LIVE step); #166 `npm audit --omit=dev --audit-level=high`
  in CI, which forced **react-router-dom 7** (no fixed 6.x); #167 own designs uploaded to
  `media/<wedding>/designs/` instead of base64 rows (old ones still work); #168 the landing page's
  animations use `m.*` in `<LazyMotion features={domAnimation}>` (App.tsx): first download 229.9 KB
  after router 7, now **218.7 KB**. First-download files must use `m.`, not `motion.` (planner pages
  may use `motion.`); tests map `m` to `motion` in `src/test/setup.ts`.
- Before 2026-12-08, **main** was at PR #155 (the founding list, merged 2026-12-05; #152 and #153 the same day). #152's own test found that the
  confirmation link left a new couple signed in on the landing page; it now opens their planner
  (`arrivedFromSignupLink` in `supabase.ts`, `AuthLinks`). #145 (merged 2026-12-03: Seating, Invitation, quick search and reminders translated).
  Then, same day: #146 (the reply form goes away after a reply in Celestial, Amalfi and Art Deco; `/demo` opens
  on the Overview), #148 (checkout windows and starter tasks translated), #149 (the daily reminder card follows a language that
  arrives late). #147 was closed: a duplicate of #145 from the other chat. Before starting, look at
  the open PRs (`gh pr list`), not only main.
  Earlier, PR #108 (merged 2026-11-13): one Invitation page (invitation, replies, share
  link, open-to-guests switch) and the Registry in the Silk desk look. The separate wedding
  website is retired; migration `0021_registry_on_invitation.sql` (registry now travels with the
  live invitation; nothing deleted) ran on production at merge. Terms and privacy no longer
  promise a website. Before #108: the Silk planner (#103-#107), the Twofold rebrand (#96), the
  landing rebuild (#97); Phase 1 and most of Phase 2 of the production audit.
- Terms promise "we won't take away features from a plan you have already paid for". Retiring the
  website was fine only because Stripe isn't live yet; once it is, removing a paid feature needs
  a plan for existing buyers.
- PR #110 (2026-11-14): designs with their own story section mark it `data-luma-story` (words:
  `data-luma-story-text`) so `luma-bridge.js` hides it when the couple wrote no story (Glasshouse,
  Red Thread, All In, Cinema). A new design with a custom story section needs the same markers.
  Bump `luma-bridge.js?v=` in every design when the bridge changes (now v=3).
- PR #111 (2026-11-14): Celestial and Mirror Palace openings start only once `html.luma-loading`
  is removed (the page is hidden until the couple's details load). Any design with a timed
  opening must do the same, or guests arrive mid-animation. Note: the in-app test browser
  freezes CSS animations when its window is off screen; judge animation timing on a real phone.
- PR #112: a reset link no longer traps people on /new-password (AuthLinks redirects once).
- PR #113 (2026-11-14): Italiana retired. Display type is Cormorant Garamond: page titles Light 300
  upright (`h1.font-display`), section/card titles italic 400 (`h2/h3.font-display`, `.pl-card-h`).
  Owner rejected bold/generic serifs; never use semibold or bold display type. Planner grows to
  1560px on 2xl screens.
- **Done: Invitation page redesign "A + C"** (owner's choice, mocks at
  https://claude.ai/artifact/Va1KAjFt6eU2nJos3qcjJu): full-screen invitation edited in place
  (click text to type, dashed "+ Add" for empty sections, floating bar: design, colours,
  phone/desktop, see as guest), plus a guided first-time walk-through. **1b done (#114):** the
  invitation fills the page, studio designs show live in a same-origin iframe (`/designs/*` may be
  framed by 'self' only), tools open sheets from a floating bar, sharing lives in the Share sheet.
  **2 done (#116):** built-in designs are edited in place (`Editable`, `InviteArt` `edit` prop:
  names, lines, venue, date picker, + Add for photo/replies); the planner's studio preview loads
  `?preview=1&quiet=1` and the bridge skips the opening. **3 in progress:** studio designs edited
  in place, loaded with `?preview=1&quiet=1&edit=1`; the bridge posts `twofold:edit` to the
  planner, which saves through `studioEditPatch` (`src/components/dashboard/studioEdit.ts`).
  Done: Celestial, Mirror Palace (#117), Amalfi, Art Deco (#118), Riviera, Palm Springs (#119),
  Palm Shadow, The Tide (#120), Cinema, All In (#121), Red Thread, Glasshouse (#122), Liquid
  Gold, Inscription (#123), Map, Plaster (#124): all 16 done. Capitals must come from CSS, not `toUpperCase()`,
  or typed names are saved in capitals. Inscription's stone.js leaves editable lines unsplit. Markers: `data-edit="key"` (+ `data-edit-label`) makes text
  editable (keys: partner1/2, venueName, venueAddress, hashtag, story/story1/story2, or the
  design's own `extras.texts` key); `data-follow="key"` copies follow without being editable
  (cards, credits); `data-follow-names` lines show "A & B". Nothing inside `aria-hidden` is
  editable. Bridge is v=10 (reads typed letters, never innerText, which applies CSS capitals; in the editor a line hidden for being empty shows as a dashed "+ Add" slot, and an empty story section stays visible). "+ Add" for studio designs: #125. **4 done (#126, merged 2026-11-15), guided walk-through:** `InviteGuide.tsx`, an onyx panel beside the invitation (above the bottom nav on a phone), one question per step (names, opening lines on built-in designs, date and venue, story on studio designs, replies, share). Offered once per wedding per device (localStorage `twofold.inviteGuide.seen.<weddingId>`), "Guide me" in the bar reopens it. Built-in designs mark zones with `data-guide` and dim the rest; studio designs are pointed at by the bridge (planner posts `twofold:guide {keys}`, the bridge rings the first visible line and posts `twofold:ready` after each reload). The walk-through panel was never seen on a preview (previews need a sign-in): check it once on the live site, phone first.
- PR #127 (2026-11-15): `docs/FOUNDER-FINDINGS.md`, the founder skill pack's business review (working files local in `founder/`, gitignored). Verdict "not yet": 8 of 100 *simulated* buyers; the fix is trust (own domain, free previews with the couple's names and photo, a plain privacy summary). Next step it names: trademark search for TWOFOLD, then register twofold.wedding (+ .eu). Launch plan: waitlist from 30 Nov, launch 11 Jan 2027. Its "apply migration 0021" task is stale (ran at #108's merge).
- Studio designs end with "Made with Twofold · host" (#128), added by `luma-bridge.js` (`renderCredit`, `#tf-credit`, a link home), like the built-in designs' footer. Bridge is v=13.
- **Free design previews** (#129, merged 2026-11-15; the bar now stays visible while the walk-through is open), the findings' top offer item: every design, classic and studio, can be chosen and edited on any plan (Luxe ones move in the planner too); a banner and the Share sheet say guests see it once the plan includes it. Guests are guarded on both sides: `api/invitation.ts` already 409s a studio design the plan lacks, and `GuestInvite` now falls back to the free design (`designOnPlan` in `plans.ts`) for a classic one. **Then (feat/free-look): block until they pay** (owner's choice): own colours, lettering and photo can be tried on any plan too; while the invitation has anything the plan lacks (`sendGate` in `src/lib/sendGate.ts`), the Share sheet shows "Ready once it's on your plan" (upgrade, or "Use what my plan includes" = `sendableNow`) instead of the link, "Open to guests" won't switch on, and copy-link (Share, Cmd-K, dock), personal links and the reminder are held. The guest page shows own colours/photo only with `customize`. Same PR: Celestial's story photo keeps its own shape (was cropped to 4:5).
- **Code audit (2026-11-15), in progress.** Done and merged: #132 (error reporting was never
  started: `initReporting()` now runs in `main.tsx`; the Stripe webhook grants a plan only when
  the checkout is paid and handles `checkout.session.async_payment_succeeded`; a couple's own
  design is an image only, stored HTML pages show in `sandbox=""`; migration 0022 caps
  `custom_templates` size; passwords need ten characters), #133 (dead code, `netlify.toml` gone,
  lint/test tools in `devDependencies`, package named `twofold`), #134 (`lazyPage()`: only the
  landing page ships in the first download, 297 KB to 202 KB), #135 (`useToasts()` / `useSync()`
  are their own contexts; `useApp()` no longer carries toasts or the save status), #136 (merged
  2026-11-28: no inline script on app pages, `/designs/` keeps it; the retired website out of the
  data layer, the `website_config` table stays; bold becomes medium in the planner chrome).
  **Unverified before Stripe goes live:** that the webhook reads the raw body on Vercel (send a
  Stripe test event; it logs a clear line if the body arrives empty). Also not checked: that
  migration 0022 ran on production, and the bold-to-medium change on the planner screens (behind
  sign-in).
- **To do from the code audit, in this order** (owner back 2026-11-28):
  1. **Done (#137, merged 2026-11-28):** plain addresses (`BrowserRouter`; old `/#/` links are rewritten in place by
     `src/lib/legacyHash.ts`, imported first in `main.tsx`; Supabase's `#access_token` links are
     left alone; `go()` navigates from outside the router; bridge v=14), and `/invite` served by
     `api/invite-page.ts` with the couple's names, date and place in the title and `og:` tags
     (open invitations only, never the guest's name). Never link with `#/` again. After merge:
     paste a fresh guest link into WhatsApp to see the preview (previews couldn't be seen on the
     preview deployment: its Supabase isn't configured, `/api/health` there is 503).
  2. **Done (#138, merged 2026-11-28):** `e2e/money-path.spec.ts`, CI job "End-to-end" (about 20 s): sign up, set up
     the wedding, add a guest, open to guests, a guest says yes from a second browser, the couple
     sees it. Local Supabase (`supabase start`), Cloudflare's public Turnstile test keys, and the
     real `/api` functions served by `vite` through `e2e/vercel-api.js` when `E2E_API=1`. The
     checkout step runs only with a repo secret `STRIPE_TEST_SECRET_KEY` (sk_test_, owner to add).
     A UI change that renames "Begin our plan", "Add a guest", "Share", the "Open to guests"
     switch, "Joyfully accept" or "Send my answer" must update the spec.
  3. **Done (#139, merged 2026-11-30):** CI fails if the landing page's first download (entry script, preloads,
     CSS, gzipped) passes 230 KB (`scripts/check-bundle.mjs`, `BUDGET_KB`; it was 217 KB), or if
     knip (`npm run check:dead`, pinned knip@6.44.0 via npx, config `knip.json`) finds an unused
     file, export or dependency. Exports used only inside their own file are allowed. It found
     the funnel tracker `track()` was never called: signup, first_guest, share_link and purchase
     now report (`first_rsvp` still doesn't).
  4. **Done (#140, merged 2026-11-30):** partner presence. A chip in the planner bar, "Boris is on Seating" (or "is
     here too"), from Supabase Realtime presence on a PRIVATE channel `presence:<wedding id>`.
     Migration 0023: `can_use_presence(topic)` (members only, malformed topics refused) and two
     policies on `realtime.messages`; pgTAP block20. Client: `joinPresence()` in `api.ts`,
     `usePresence()` in `store.tsx` (its own context), `PresenceChip` and `pageName()` in
     `Shell.tsx`. Shares only a first name (sign-up's `partner_a`) and the page path. The
     end-to-end test now signs a second member in and checks each sees the other.
  5. **Translations, in progress.** Done (#141): the guest's invitation page in all five
     languages, from the wedding's locale. **PR #142:** the planner, part 1: the frame around
     every page (save status, presence, account menu, delete sheet, quick actions), Overview,
     Budget, Timeline, Registry; "5m ago" (`timeAgo`) follows the wedding's language. All lines
     live in `src/lib/text/<lang>.ts`: English is built in (the fallback); the other four load
     only when a wedding speaks them (`loadLocale` / `useLocale` in `i18n.tsx`), because the
     size check failed at 238 KB with everything bundled (now 222 KB). `translate()` falls back by
     language (fr-CA reads French). Meals show translated, stored in English (`MEALS`).
     `text.test.ts` fails if a language misses a line or a `{token}`. **PR #143:** Guests and
     Vendors (vendor statuses and kinds, like meals, show translated but are stored in English).
     **PR #145:** Seating (and the printed sheet) and the Invitation page with all its sheets,
     the walk-through and studio-design details. English for these lives in
     `text/en-planner.ts`, loaded on demand (`loadLocale` always fetches it; the planner frame and
     the guest page wait for it in `App.tsx`, tests in `src/test/setup.ts`), so the first download
     stayed at 224 KB. New English planner lines go there, not in `text/en.ts`. The built-in
     invitation's own words ("The wedding of", "Save the date") now follow the couple's language
     on the guest page too, as do the share message and reminder. Default table names are written
     in the couple's language when a table is added. Same PR: the Share sheet's laptop grid left
     its words 0px wide in the 440px sheet (since #114), now one column. Then, same PR: Cmd-K,
     reminders (`nudgesFor(db, day, t)`), the Overview's calendar and the store's own messages
     (`live.*`, kept in `text/en.ts` because they can show before the planner's lines load). The
     side menu now uses the pages' own names; its dot for new replies works again; the reminders
     panel no longer runs off a phone's left edge. **PR #148:** the upgrade and checkout windows, plan descriptions, the
     return from Stripe, onboarding errors, and a new couple's starter tasks (saved in the language
     chosen at sign-up, so they don't change if the language does). These lines are in `text/en.ts`
     (they show outside the planner). Names split at "&" or "and" in the couple's language
     (`src/lib/names.ts`). **PR #151:** sign in, begin your plan, both password
     pages, the day picker and the cookie note (`au.*`, `day.*`, `cn.*`), in the browser's language,
     since nobody has signed in yet. `spoken(locale)` in `i18n.tsx` picks it ("fr" and "fr-CA" read
     French, Dutch reads English); the set-up form starts from it too. The cookie note is in the visitor's
     language even over the English landing page. **PR #152:** the
     confirmation and password emails, `supabase/templates/` (one template each, five languages, picked
     by `locale`, which sign-up now saves on the account). They are **pasted into the Supabase
     dashboard by the owner** (GO-LIVE step 2), so a change in the repo changes nothing until pasted.
     Never put names from sign-up in them (a stranger could write to anyone in our name). CI sends
     them for real (`e2e/emails.spec.ts`) with a generated `supabase/config.toml`: never commit that
     file, the GitHub integration could apply it to production. Same PR: on a phone the cookie note
     covered the sign-up button with no way to scroll it clear; it now sets `--notice-h` while open and
     the sign-in pages leave that room. **Still English:** the legal pages (lawyer's text: never
     translate them ourselves) and the design names. The studio designs' planner lines
     (`api/_lib/studioDesigns.ts`: descriptions, fields, hints, examples, choices, track names) are
     translated as `sd.<the English>` in `text/<lang>.ts` (`studioText()` in `StudioDesigns.tsx`;
     `text.test.ts` fails if a catalogue line has no key), and the in-place editor's labels by the
     bridge (`data-tf-label`, set again once the dictionary loads). **The 16 studio designs themselves are
     translated (#175-#183, see the 2026-12-09 entry).** Translations are mine: a native speaker should read them
     (German uses Sie; Spanish speaks to the couple as vosotros, to a guest as tú).
     **Also in #145:** a guest who presses "Send my answer" before Cloudflare's check clears no
     longer loses the press: the page sends once it clears.
  6. **Done (#161-#164):** the 1,000-line files split.
  7. Smaller. **Done:** own designs in storage (#167), a rate-limit hash key (#165), a
     dependency audit in CI (#166). **Left on purpose:** WebP for `public/images` (they're
     planner-only, not on the landing page, and couples' saved choices point at the `.jpg`
     addresses); `supabase/config.toml` in the repo (the GitHub integration could apply it to
     production; CI generates its own and it must never be committed); dropping `website_config`
     deletes couples' old website rows on production for good, and `get_public_wedding`,
     row versions (0018) and realtime (0019) still name it: a migration needing the owner's yes.
- **Ad recordings (2026-11-30, Mac):** `marketing/recordings/`: the real screen side of the planned
  short ads (chat receives the invitation link, Celestial opens, the guest replies, the answer lands in
  the planner), 1080x1920 MP4s in `clips/`, re-recordable with `node marketing/recordings/record.mjs`
  (encoder is macOS Swift, no ffmpeg). AI shots of people are still to make (ElevenLabs, Kling 3 Pro;
  owner has no credits yet). Rules in its README: scenes, not testimonials; a generic chat, not WhatsApp.
- **Design audit (2026-11-15), parked:** `docs/DESIGN-AUDIT.md`. Golden Hour prototype (the
  proposed Plaster replacement: live sky, sea and sun for the couple's date and place) is on
  `proto/golden-hour`, draft PR #131, not for merging as is.
- **To do: remake the Plaster design from scratch.** Owner, 2026-11-14, on a phone screenshot of
  the card half out of its envelope: "looks like shit". Not a polish pass: a new direction,
  pitched in words first (romance and luxury sell; see the bar set by Celestial and Mirror Palace).
- PR #115: Red Thread measured a hidden section after #110. Designs must never measure or
  trigger on a section that may be hidden; use the first visible one.
- Unresolved: owner saw the dashboard wider than the phone screen after zooming out on an iPhone,
  on a preview URL with a near-empty plan. Not reproduced with demo data at 375px.
- The GitHub CLI (`gh`) is installed on the Windows PC, signed in as `tedovelchev08-oss`.
- **PR #153:** "Invite your partner" no longer claims "Invitation sent" (nothing sends an email: the plan is
  shared when the partner signs up with that address). It says so and hands over a message for WhatsApp
  or to copy (`InvitePartner.tsx`). Not yet seen with a real account. A real email can wait for the domain.
  Invites not yet used are listed there and can be removed (`pendingInvites`, `withdrawInvite`; the owner's
  delete policy was already in 0002, so no migration). Removing a partner who has already joined isn't possible in the app.
- **Founding list (PR #155, merged 2026-12-05; migration 0024 ran on production at merge):** before payments open, `/founding`
  takes an email (consent tick, Turnstile, optional wedding date) and Upgrade becomes "Tell me when I can
  pay" (records the plan wanted). One switch, `VITE_FOUNDING_LIST=1`, read by the app and by
  `api/founding-list.ts` / `api/create-checkout.ts` (409 while on). **Off on live** until a lawyer approves
  `docs/legal-drafts/founding-list-privacy.md` (it also asks whether the one email counts as marketing:
  the policy says we send none). Migration 0024 (`founding_list`, service role only), pgTAP block21,
  e2e `founding.spec.ts` (CI's Playwright server runs with the switch on). Founding prices
  (`FOUNDING` in `plans.ts`: 39/79, 50 couples, until 2027-03-31) are charged at checkout since #157
  (GO-LIVE 5 lists the Stripe prices to create).
  While on, the upgrade window's header says "Founding price · payments open soon" instead of Stripe
  checkout. Live check after merge: `POST /api/founding-list` answers 404 (off), as it should.
- **Go-live is blocked on the owner, not code** (`docs/GO-LIVE.md`): business registration and
  VAT, lawyer review of the legal pages, an email provider on an own domain (until then real
  couples get no sign-up emails), Stripe live mode, Supabase URL settings, Turnstile in
  production. Buying the Twofold domain unblocks the most.
- **Parked:** an on-screen assistant (a glass "light" avatar was favoured over an illustrated
  persona). The reminder rules it would use already exist in `src/lib/nudges.ts`.
- Invitation designs live in `public/designs/`. Some still carry "Luma" in file names, storage
  keys and `assets/CREDITS.txt`; credits are guest-visible-adjacent and should say Twofold.
