# Objects for the invitations

Made in Blender, used by the designs in `public/designs`. Frames go to `Desktop\Work\renders` (not in git);
the `pack` scripts turn them into the small files the page loads. Times are on the laptop's RTX 2070.

| Script | Makes | Then | Time |
|---|---|---|---|
| `cast_gold.py letters` | Liquid Gold: A-Z and &, 20 frames each | `pack.py` | 14 min |
| `cast_gold.py figures` / `merge` / `spill` | 0-9, two pools into one, the shared link's ground | `pack.py` | under a minute each |
| `gold_flow.py flow` / `idle` (tall, wide) | Liquid Gold: the pour (100 frames) and the moving pools (72, a loop) | `pack_flow.py` | 6 to 15 min each |
| `gold_flow.py river` / `frame` | gold between the sections, the reply's frame | `pack_flow.py` | half a minute |
| `mirror_hall.py tall` / `wide` | Mirror Palace: the doors and the hall, 84 frames | `pack_hall.py` | 5 to 10 min each |
| `marble.py slab` / `shade` / `wreath` / `garland` | Inscription: the stone and its reliefs | `pack_marble.py` | 16 to 38 s each |
| `thread.py cord` / `ring` / `needle` / `linen` | Red Thread: its things | `pack_thread.py` | under half a minute each |
| `thread.py knot` (tall, wide) | Red Thread: the opening, 84 frames | `pack_thread.py` | 5 to 10 min each |

Add `test` as the last word for a few quick frames. Run with `--python-use-system-env` and `PYTHONPATH` set to
`Desktop\Work\renders\pylib` (scipy, Pillow, imageio-ffmpeg).

Learned here:
- A polished door reflects what is *behind the camera*. With nothing there it vanishes; with a lit wall it looks like paper.
- Gold lying flat mirrors one patch of ceiling and goes brown: give it a slow ripple and two soft panels overhead.
- Measure a letter's edge on a mask three times too big, or the highlights get a sawtooth.

- A drip's end must come from the liquid's own shape (`drop()`); heights read off the distance end it in a cone.
- One closed sheet of gold wants shallow ripples (`SHEET`): deep ones show as dark eyes with orange middles.
- `gold_flow.py ... from=20` renders only that frame and later; `thread.py knot` carries on where it was stopped.

At the sharper settings: letters 816 s, figures 73 s, merge 124 s, pour 622 s tall and 869 s wide, pools 369 s and 367 s.

## Art Deco (`deco_doors.py`, `deco_parts.py`, `pack_deco.py`)

`deco_doors.py <tall|wide> <out> [test]`: the lift doors and the hall, 84 frames (tall 278 s, wide 313 s on the RTX 2070).
`deco_parts.py <marble|rule|medal|panel|off|lit|dial|hand> <out>`: the page's own objects, 6 to 18 s each. Then
`pack_deco.py <renders/deco> public/designs/art-deco/assets [public/og/bg/art-deco.jpg]`.
Brass seen from straight above mirrors only what is overhead: give it a studio (HDRI), not a lamp, or it goes black.
The panel is cut in nine by CSS `border-image`, so one picture fits a form of any height.

## The Picture House (`cinema_grand.py`, `cinema_parts.py`, `pack_cinema.py`)

`cinema_grand.py <tall|wide> <out> [t=0..1] [film] [dark] [names] [test|quick] [f=a-b]`: the theatre. `film dark` renders the 144
frames with an empty screen (the page writes the names); `t=1 dark` the sharp closing frame. `cinema_parts.py`: the slot, tickets,
bulbs, poster case. Then `pack_cinema.py <renders/cinema> <assets> [og.jpg]` (it looks for the theatre in `renders/grand`).

## All In (`all_in.py`, `pack_allin.py`) and The Crossing (`crossing.py`, `pack_crossing.py`)

`all_in.py <scene> <out> [one] [wide] [test]`: `deal` (84 frames), `bet`, `back`, `button`, `felt`, `rail`, `chips-*`. `crossing.py`: `desk` (96
frames; writes the corners of the chart's open sea as JSON), `seal` (54), `compass`, `needle`, `lens`, `dividers`, `pin`. `one` is the
last frame only. `six_scenes.py` holds the props both share, and the four ideas that weren't chosen.

## The last six: Palm Shadow, Celestial, Palm Springs, The Tide, Riviera, Amalfi

Each is one script of scenes and one packer; run `<script>.py -- <scene> <out> [test] [still] [f=a-b]`, then the packer.

| Design | Scenes | Packer | Frames |
| --- | --- | --- | --- |
| Palm Shadow | `palm_sun.py` | `pack_palm_sun.py` | wall-tall, wall-wide |
| Celestial | `night_dome.py` | `pack_night_dome.py` | 30 moons |
| Palm Springs | `neon_motel.py` | `pack_neon_motel.py` | on-tall, on-wide, water: 60 |
| The Tide | `tide_sand.py` | `pack_tide_sand.py` | shore-tall, shore-wide, wash: 84 |
| Riviera | `suitcase.py` | `pack_suitcase.py` | open-tall, open-wide: 66 |
| Amalfi | `lemon_table.py` | `pack_lemon_table.py` | lunch-tall, lunch-wide: 84 |

`next_six.py` made the idea pictures and holds the props they share (`day()`, `terrace()`, `leaves()`, `printed()`).
`packing.py` is shared by the packers (`save`, `film`, `sizes`). A missing film is skipped and a `-test` draft stands in for a missing
still, so a page can be built before its long renders are done; run the packer again afterwards.
`AT=0..1` with `lemon_table.py -- lunch-tall <out> test` shows one moment of the camera's way down (it overwrites the draft).

## The two sea designs, and the second round of Riviera and Palm Springs

| Design | Scenes | Packer | Time |
| --- | --- | --- | --- |
| Starlight, Sunrise, Paradise | `gates.py` (the flight up to the gate, `end` and `near` stills, clouds), `gate_parts.py` (lanterns, doves, roses…) | `pack_gates.py` | films 460 to 940 s each (112 frames, two at a time), stills 30 to 50 s, objects 10 to 40 s |
| ideas, not built | `new_ideas.py` (twelve pictures) | none | 20 to 60 s a still |
| ideas, not built | `bold_ideas.py` (flowers, venue, slots: nine by night, six by day; needs the clouds of `gates.py`) | none | 20 to 90 s a still |
| Passage | `passage.py` (`open-tall`, `open-wide`, `ride-tall`, `ride-wide`), `passage_parts.py` | `pack_passage.py` | 4 to 9 s a frame, 368 frames; the parts 112 s |
| **Wildflower** | `meadow.py` (`field-<kind>-<tall\|wide>`, `open-<tall\|wide>`), `meadow_parts.py` (`stems`, `jar`, `ledge`, `sheet`, `packet`, `clock`) | `pack_wildflower.py` | 40 to 65 s a field, 6 s a frame of the opening |
| **Rosewater** | `rose.py` (`way-<tall\|wide>`, `open-<tall\|wide>`), `rosewater_parts.py` (`red`, `blush`, `send`, `petal`, `core`, `bud00` to `bud11`, `water`) | `pack_rosewater.py` | 8 s a picture of the way, 4.5 s a frame of the opening, 67 s for all the parts |
| **Aegean** | `aegean.py` (`house-<dome\|table\|vault\|mill\|lights>-<noon\|gold\|dusk\|night>`, `house-bells-<dusk\|night>`, `edge-<hour>`, `sails-<hour>`, `sea-<shape>-<hour>`, `home-<shape>`, `open-<shape>`, `bell`, `cupola`, `boat`, `sign`, `tag`) | `pack_aegean.py` | 2.7 s a frame of the opening |
| **Jackpot** | `jackpot.py` (`room-<tall\|wide>-<ruby\|amber\|emerald\|sapphire\|fuchsia>`, `open-<tall\|wide>`, `sym-<name>`, `coin-a`, `coin-b`, `spin00` to `spin11`, `lever00` to `lever11`, `ticket`, `panel`, `link`) | `pack_jackpot.py` | 2.2 s a frame of the opening, 22 to 37 s a room, 2 to 6 s a small part |
| Château (being built) | `chateau.py` (rooms), `chateau_parts.py` (architecture), `chateau_rich.py` (gilding, carpets, painted ceilings, objects), `chateau_attire.py` (suit), `chateau_gowns.py` (gowns), `lace.py` and `ornament.py` (drawn lace and ornament) | none yet | 40 to 190 s a still |
| ideas, not built | `venue_ideas.py` (balloons, chateau, glass house) | none | 30 to 290 s a still |
| Under the Surface | `undersea.py` | `pack_undersea.py` | 5 to 25 s a still, the sea beds 100 s |
| Dinner on the Shore | `shore_dinner.py` | `pack_dinner.py` | 13 to 45 s a scene |
| Palm Springs (replaces the motel) | `ocean_strip.py` | `pack_ocean_strip.py` | stills 190 to 240 s; the drive, 100 frames |
| Riviera (replaces the first suitcase) | `yacht.py` | `pack_yacht.py` | stills 42 to 68 s; the opening, 72 frames, about 25 s each |

Dinner on the Shore is rendered one light at a time (sky, far candles, near candles, lanterns, one candle per seat). The page adds the
pictures up (`lamps.js`), so they must stay plain linear light: view transform Standard, the exposure of each pass written in the JSON.

## What cost time here

- Real scanned props, a low camera, one warm light and a dark room read as a photograph. Clean shapes from above read as a cartoon.
- Coloured light through dust: `volume_biased` on, no volume bounces; keep the beam's lamp off everything else with light linking.
- A wide shot shows what a tall one hides: the cloth's fibres must thin outwards (`SPREAD`), and turn the room's picture (`TURN`) until
  nothing modern (a television) is behind the table.
- A film and the still that follows it only match if the film is converted to bt709 and tagged so; the packers do both.
- Names go on in the page, by the corners the render script prints: never bake a couple's names in.

`link_pictures.py <renders> public/og/bg [design ...]` frames the ground of the shared link's picture for Palm Shadow,
Celestial, Palm Springs, The Tide, Riviera and Amalfi. The names and the day are drawn over its middle, so each crop
keeps something calm there. The tide's bottle is rendered twice (`bottle`, and with `shade`, saved as
`bottle-shade.png`): clear paper from one, the glass's shadow from the other.

Render times on the RTX 2070 (final quality, seconds): the tide's films 1558 (tall), 1746 (wide), 940 (the reply's wave);
the suitcase's 1442 and 1404; one picture of the lemon table about 150, its plates 73 to 166; the motel's lit
signs 1195 (tall) and about 1800 (wide); the sunlit wall 1259 and 1879.
