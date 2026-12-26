# Invitation concepts in Blender

Six scenes, each built entirely by a Python script: nothing to open first. The scripts start from an
empty Blender each time. The five openings use CC0 scans (paper, linen, satin, plaster, travertine,
marble, foil, metal) from `Desktop/Work/blender-library`, a folder beside the repository and never in
it: run its `download.py` once, or point `TWOFOLD_LIBRARY` at another copy. `scanned()` in `common.py`
turns any of them into a material at true size. Plan and rules: `docs/BLENDER.md`.

| Script | What it is |
|---|---|
| `seal.py` | the first test: a wax seal with a monogram on cotton paper |
| `proof.py` | The Proof: a letterpress card on linen, names pressed blind, small lines inked, the day in foil; a blade of low sun crosses it, then the shutters open |
| `twoforms.py` | Two Forms: two bronze half-rings whose shadows join into one ring on a plaster wall |
| `doors.py` | The Gallery Doors: fluted stone doors open; the camera walks in to the card on a lectern |
| `envelope.py` | The Envelope: on black silk, the flap opens right over and lies flat, the card slides out over it and rises |
| `campaign.py` | The Campaign: brass Bodoni initials on travertine, oxblood plaster, window light |
| `sealload.py` | a loader: 24 frames of wax pooling and a two-ring stamp pressing in |
| `common.py` | shared materials (paper, travertine, plaster, brass, silk, linen), lights, camera, output |

The names on the cards are samples (Ana & Boris, as in the planner's demo). On a real invitation
the page sets the couple's own names live; they are never baked into a render.

## Run them on the Windows laptop (RTX 2070)

The scripts find the graphics card themselves (OptiX on an RTX card) and print
`Rendering on OPTIX ...`. If they print `No graphics card found`, check Blender → Edit →
Preferences → System → Cycles Render Devices.

1. Once: add the three Python packages the scripts use to Blender's own Python. In PowerShell
   (change `5.3` if your Blender is another version):

   ```bash
   & "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" -m pip install scipy pillow imageio-ffmpeg
   ```

2. Render, from the repository's folder. The last word is where the files go:

   ```bash
   & "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b -P art\blender\concepts\twoforms.py -- both C:\Users\tedov\Desktop\Work\renders
   ```

   The word after `--` is the mode:
   - `test`: one small frame (400 × 500), to check a change quickly. Add a frame number to pick it.
   - `still`: the full-quality still (1080 × 1350, 256 samples), as `<name>.png`
   - `clip`: the entry clip (1080 × 1350, 64 samples) as `<name>_frames/` and `<name>.mp4`
   - `both`: still, then clip

   The seal takes its own arguments: `seal.py <out.png> <width> <height> <samples>`.
   `sealload.py` takes only the folder for its frames.

3. To see a scene in Blender itself instead, run the script without `-b` and press F12.

## Rendering bigger

Sizes and samples are set at the top of each script (`reset(1080, 1350, 256)`) and in its last
lines (`render_clip(..., 1080, 1350, 64)`). These sizes are meant for the graphics card. On the
cloud's processors the clips took 15–30 minutes each at the old small size (432 × 540, 16–24
samples): on a processor, go back to those sizes.

On the laptop's RTX 2070 (2026-12-26) a 1080 × 1350 clip frame at 64 samples takes about 5 s, now that
the scene is kept between frames and denoised on the card (it was 12 s before). Two Forms, still and
clip, took 15 minutes at the old speed.

Blender ignores packages pip installs with `--user`, and a `--user` install run from inside the Claude
app lands in the app's private AppData, which Blender started anywhere else can't see. Install them into
a plain folder instead (leave numpy out of it: Blender has its own) and add that folder to `PYTHONPATH`:

```
& "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" -m pip install --target C:\Users\tedov\Desktop\Work\renders\pylib scipy pillow imageio-ffmpeg
Remove-Item -Recurse C:\Users\tedov\Desktop\Work\renders\pylib\numpy*
$env:PYTHONPATH = "C:\Users\tedov\Desktop\Work\renders\pylib"
& "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe" -b --python-use-system-env -P art\blender\concepts\twoforms.py -- both C:\Users\tedov\Desktop\Work\renders
```

`TWOFOLD_CPU=1` forces the processor, for comparing.

## Learned while fixing them (2026-12-27)

- **Foil and brass show what they face.** Each needs a dim panel where a mirror lying there would show
  it to the camera (`FoilGlow`, `Softbox`), and nothing bright beside it. Too bright and gold goes white.
- **Small type can't be pressed blind**: the paper's grain is as deep as the letters. Ink it.
- **A real envelope's flap grows out of the front sheet**, so once open it lies under the card.
- **Flutes and other relief you should see must be geometry**, lit from the side; as a bump map they vanish.
- Apply an object's scale before giving it a `scanned()` material, or the scan stretches.
- The Campaign keeps its procedural brushed brass: a scanned gold looked flat and pale on it.

Full stills at 1080 x 1350, 256 samples: 9 to 45 s each on the RTX 2070.

The four materials (liquid gold, champagne, glass, pearl) are in `../materials/liquids.py`.
