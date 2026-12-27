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

## The Picture House (`cinema_house.py`, `cinema_parts.py`, `pack_cinema.py`)

`cinema_house.py <tall|wide> <out> [frame] [cut]`: the curtain and the lit screen, 84 frames (tall 407 s, wide 449 s on the
RTX 2070); `cut` leaves the screen see-through, so a couple's photo can play behind the velvet.
`cinema_parts.py <bulbs|bulbsoff|slot|ticket|case|film|board|drape> <out>`: the page's own objects, 6 to 13 s each, drawn at
1 mm = 1 phone pixel. Then `pack_cinema.py <renders/cinema> public/designs/cinema/assets [public/og/bg/cinema.jpg]`.
