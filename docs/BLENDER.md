# Blender: real objects for the invitations

The plan for making invitation pieces in Blender (owner's go-ahead, 2026-12-26). It is written for
the chat on whichever computer does the rendering, which has none of the earlier conversation.
Read `DESIGN.md`, `PRODUCT.md` and the Status in `CLAUDE.md` first.

## Why Blender

The designs that worked are made from **one real object**. Orange Grove is a real 1714 garden
book: its leather, its paper, its engravings. What the owner rejects as "AI slop", "flat" or
"basic":

- scenery drawn in SVG or CSS
- a card floating on a coloured wall
- invented soft shadows and colour washes
- spaced-out sans capitals and boxed buttons
- a design that "just opens to it", with no entry moment

Blender lets us make the real object ourselves, under real light, when no old scan exists. Good
candidates are a wax seal, an envelope, letterpress paper, gold foil, a ribbon, a ring box, silk,
marble or velvet. Weak ones are people, flowers and anything organic: leave those to public-domain
scans (the Orange Grove method).

## Which computer

Render on the **Windows laptop** (MSI GP65 Leopard: i7-10750H, 16 GB, **NVIDIA RTX 2070, 8 GB**). The
2070 has ray-tracing cores, so Cycles with OptiX is several times faster than its processor or a
basic Apple M-chip, and its denoiser gives clean frames with fewer samples. Its 8 GB of video
memory is plenty for invitation-sized scenes. A Mac with an Apple Silicon chip also works (Cycles on
Metal), but more slowly.

The two-computers rule applies to a third one too: `git pull` on main first, one branch per piece
of work, never the same branch on two machines at once.

## Setup (once, on the rendering laptop)

1. Install Blender (current LTS) from blender.org. In Preferences → System → Cycles Render Devices,
   choose **OptiX** and tick the RTX card. Keep the NVIDIA driver up to date.
2. Install the `blender-mcp` add-on in Blender, start its server from the add-on's panel, and add the
   Blender MCP connector to Claude on that laptop. Check that its tools show up in the chat.
3. To put renders into the designs from that laptop too: install git, Node 22 (`winget install
   OpenJS.NodeJS.22`, user scope, then open a new terminal), clone the repo and run `npm ci`.
   Otherwise render there and commit the results from the PC or Mac.

## The scripts so far

`art/blender/concepts/` holds the scenes built so far (the wax seal and five invitation openings), each
one Python script, with a README on running them on the laptop's graphics card. They were first
rendered in a cloud session on its processors, which is 5–10 times slower.

## How we work

- Claude builds scenes by writing Blender Python through the connector, renders small test frames,
  looks at them and adjusts, in rounds. Show the owner a still before animating anything.
- Prefer procedural materials (noise, displacement, layer weights) over downloaded textures.
  Free CC0 textures and HDRIs (e.g. Poly Haven) are fine, but **each download needs the owner's
  OK first** (file, source, size). Write every source in the design's `assets/CREDITS.txt`.
- No AI-generated imagery (ElevenLabs and IDK credits are paused) and no people.
- Lighting: one key light or a real HDRI and a dark ground. No coloured studio gradients.

## The couple's own words

Names, dates and places are **never baked into a render** for the general look: the guest page
writes them as live text over or into the scene (see how Orange Grove sets gold-tooled names on its
cover). One render serves every couple. A per-couple render (names truly pressed into the wax or
foil) would be a separate, paid feature, rendered once when the couple chooses it, never on the fly.

## What goes into a design

- **Stills:** WebP plus a JPG fallback, about 1170 px wide for a phone screen (390 px at 3x).
  Keep each under ~300 KB.
- **Openings and moments:** a short clip (2–4 s) as MP4 (H.264) plus WebM, muted, `playsinline`,
  ~1080 px wide and under ~1.5 MB. For a moment that must respond to the guest's finger (say, the
  seal cracking as it is dragged), use a WebP frame sequence (24–48 frames) and scrub it in code.
- **Live 3D** (a glTF the guest can turn) at most once per design, compressed (Draco or Meshopt),
  under ~1 MB, and only if a clip can't do it.
- Every moving piece has a still for `prefers-reduced-motion`. A timed opening waits for
  `html.luma-loading` to be removed (#111). Guest text stays at least 12px.
- Files live in `public/designs/<id>/assets/`. Keep the `.blend` sources out of the repo unless
  they're small (under ~20 MB, in `art/blender/<id>/`); otherwise keep them on the rendering laptop
  and say where in the PR.
- The home page gallery needs `public/landing/inv-<id>.jpg` (`node scripts/landing-shots.mjs`), and
  the link preview needs a look in `api/_lib/previewImage.ts` (see CLAUDE.md, 2026-12-12).

## First test: a wax seal

The smallest thing that proves the quality, before any new design is built on it.

1. A deep red wax seal on heavy cream cotton paper with a deckled edge, lit low from one side so
   the paper's fibres and the wax's ripples show. The impression is a monogram: two serif initials
   and an ampersand, in the Cormorant style (`DESIGN.md`).
2. A still, 1170×1500, shown to the owner.
3. If the owner likes it: a 2–3 s clip of the seal cracking in two and the halves settling, with the
   paper lifting slightly. Render it as a clip and as a 36-frame sequence to compare on a phone.
4. Judge it on a real phone at 375×812, next to Orange Grove's cover. If it doesn't hold up
   there, stop and say so rather than polishing.

If it passes, the next step is pitching a design in words that is built around it (an envelope
opening, perhaps), the way Orange Grove was pitched, before building.

## Other uses, later

- Product pictures for the home page and ads: an invitation on a phone resting on linen beside
  the rings. These are scenes, not testimonials (see `marketing/recordings/README.md`).
- Richer backgrounds for the WhatsApp link pictures.
