# Objects for the invitations

Made in Blender, used by the designs in `public/designs`. Frames go to `Desktop\Work\renders` (not in git);
the `pack` scripts turn them into the small files the page loads. Times are on the laptop's RTX 2070.

| Script | Makes | Then | Time |
|---|---|---|---|
| `cast_gold.py letters` | Liquid Gold: A-Z and &, 20 frames each | `pack.py` | about 5 min |
| `cast_gold.py figures` / `merge` / `spill` | 0-9, two pools into one, the shared link's ground | `pack.py` | under a minute each |
| `gold_flow.py flow` / `idle` (tall, wide) | Liquid Gold: the pour (100 frames) and the moving pools (72, a loop) | `pack_flow.py` | see below |
| `gold_flow.py river` / `frame` | gold between the sections, the reply's frame | `pack_flow.py` | half a minute |
| `mirror_hall.py tall` / `wide` | Mirror Palace: the doors and the hall, 84 frames | `pack_hall.py` | 5 to 10 min each |

Add `test` as the last word for a few quick frames. Run with `--python-use-system-env` and `PYTHONPATH` set to
`Desktop\Work\renders\pylib` (scipy, Pillow, imageio-ffmpeg).

Learned here:
- A polished door reflects what is *behind the camera*. With nothing there it vanishes; with a lit wall it looks like paper.
- Gold lying flat mirrors one patch of ceiling and goes brown: give it a slow ripple and two soft panels overhead.
- Measure a letter's edge on a mask three times too big, or the highlights get a sawtooth.

The pour and the pools took, in order (flow tall, idle tall, flow wide, idle wide): 107 s 64 s 141 s 72 s 
