# Orange Grove: the closed book in Blender

`book.py` builds Orange Grove's closed book as a real object: a tall calf-bound book on a dark
walnut desk, its cover tooled in gold (double rule, corner rosettes, the design's own 1714 printer's
ornament), with a rounded spine, raised bands and the page edges showing. One warm, low key light
rakes across the tooling, and a dim studio HDRI gives the gold something to reflect.

Real materials: CC0 scans from Poly Haven (`brown_leather`, `smoked_walnut_veneer`,
`brown_photostudio_02`; the owner's OK, 2026-12-26). The script downloads them on its first run into
`textures/`, which git ignores. The leather is tinted toward, and mottled with, the design's own
1714 binding (`public/designs/orange-grove/assets/leather.jpg`).

The couple's names are never in the render: the centre of the cover stays blank, and the page
sets the names in gold over it. `names` mode tools sample names (Ana & Boris) into the leather
instead, only to show how a render made for one couple would look.

## Run (Windows laptop, RTX 2070)

From the repository folder, with the packages from `../concepts/README.md` installed. It should
print `Rendering on OPTIX`. Each full-size still takes about 30 seconds.

```powershell
$env:PYTHONPATH = "C:\Users\tedov\Desktop\Work\renders\pylib"
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python-use-system-env -P art\blender\orange-grove\book.py -- still C:\Users\tedov\Desktop\Work\renders\orange-grove
```

Modes: `still` (1080 x 1920, 256 samples, blank centre: `book.png`), `names` (the same with sample
names: `book-names.png`), `test` (540 x 960, 48 samples). To set your own size, add
`<width> <height> <samples>` after the folder.

To look at the scene in Blender, run it without `-b` and press F12; the camera, the key light
(`Key`, a pool of light on the book) and the book's parts are named objects.

## Judged on the RTX 2070 (2026-12-26)

At full size the gold rules and tooled names are crisp and the leather grain is fine. The pale desk,
the haze on the cover and the near-white spine are fixed (flat faces were shaded as if curved, the
lights were too strong, and the spine was too glossy). The spine now has the cover's old-calf layer and
matches it (2026-12-27; it was orange before). Judged at full size, still and names. Left: the short
rule under the names breaks into dashes, and the inner hairline is a little rough up close.

`black_walnut_veneer_01` was tried for the desk: its fine ridges look like corrugated card at this
scale, so `smoked_walnut_veneer` stays.

Next: put the still behind the live cover on a phone, next to the current Orange Grove.
