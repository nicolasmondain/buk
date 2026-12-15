# Importing a real flash

`scripts/buk_flash_import.py` converts a motif from a sheet (scan or photo of a drawing) into a
flash that follows the buk contract. It is the main route to a quality drawing.

## What the script does

| Step | Method | buk result |
|---|---|---|
| Paper | median color of the light pixels (yellow, cream, brown); everything is measured against it | — |
| Pen line | "black-hat" (darker than its surroundings, even on a red fill), skeleton, joining broken ends, smoothing | `lining` RL5, 0.8 mm |
| Silhouette | union of everything drawn, holes filled, smoothed outline | `bold-line` RL11, 1.4 mm |
| Fills | each region closed by the lines takes its dominant color and fills up to under the line | red → `solid-red`; thick black and green → `solid-black`; blue → `whip` |
| Cleanup | small pieces cut by the crop and black fills at the edge (sheet grommets) removed | — |

## When the import breaks: `buk_trace.py`

The import follows pen lines on paper. On flat digital artwork, thick lines or a small capture it
gives broken lines, an empty flash or a black blot: look at the render, and when it is broken use
`scripts/buk_trace.py image.png --width-mm 70 --title "…" --out flash.svg` instead.

| In the image | buk result |
|---|---|
| Red | `solid-red` RM11 |
| Yellow, gold | skin (no such color in buk) |
| Dark shape that gets wider than 2.4 mm | `solid-black` RM13 |
| Hatching or stipple (strokes less than 1.2 mm apart, over at least 10 mm²) | `whip` RM9 or `pepper` RL7, with the direction of the fade |
| Other dark strokes | `lining` RL7, on their center |
| Silhouette | `bold-line` RL11 |

Blue, green and any other dark color become black. The result is a base, like an import: render
it, run the `CRITIQUE.md` loop, rework.

## Cropping

- Tight frame around the motif with ~3% margin; no piece of the neighboring motif.
- Find the coordinates on a version of the sheet downscaled to 1000 px with a grid
  (see `research/design/flash_cc0.py`, which keeps the scale and the box of each motif).

## After the import: usual touch-ups

1. `buk_render.py` then the `CRITIQUE.md` loop.
2. **Lettering**: small handwritten letters (banners) often come out distorted. Erase them and
   set the text again (same procedure to change the text of a classic):

   ```python
   import sys; SKILL = "skills/buk"  # the buk skill's folder (plugin: ${CLAUDE_PLUGIN_ROOT}/skills/buk)
   sys.path.insert(0, f"{SKILL}/assets/components")
   from buk_components import Flash
   from buk_classics import lettering
   f = Flash.from_svg(f"{SKILL}/assets/classics/swallow_friends.svg")
   f.mask_shape("M27 67.5 L40 70.5 L53 77.5 L62 78.5 L63.5 82.5 L58 85 L46 81.5 L33 77 L26.5 73.5 Z")
   lettering(f, "MOM", 46.5, 77.6, 6.2, ang=24)     # center (mm), height, banner angle
   f.write("flashes/swallow-mom/swallow-mom.svg")
   ```
   Find the banner shape and angle with `buk_render.py` + a mm grid.
3. **Colors**: the blue of old flashes becomes black shading; green becomes solid black.
   Check that it stays readable; otherwise turn the area into skin.
4. **Size**: below ~5 cm, the fine hatching on leaves clogs up: remove it.

## What we import, what we don't

Public domain (CC0: Smithsonian sheets, Wikimedia Commons categories — check the drawing quality before importing), the person's own drawings,
flashes bought with a usage license. Never an image from a blog, Instagram or a living artist
without their consent: we analyze it (principles), we don't copy it.

`/buk:import` and `/buk:flash` accept `--origin own|cc0|licensed|stock|analysis`: the person states the
origin up front instead of being asked. It answers the question, it does not waive the rule: `analysis`
imports nothing, `stock` goes to `flashes/private/`, and a visible signature or watermark wins over
the declared value.

`--private` (on `/buk:flash`, `/buk:import`, `/buk:stencils`, `/buk:session`) puts or reads the flash in
`flashes/private/<name>/` (ignored by git) instead of `flashes/<name>/`.

## Stock image sites (Magnific/Freepik, etc.)

Their free licenses allow use in **your** final project, but forbid putting the files (original or
modified) in a collection others can download — so in this public repo. For a stock motif meant for
**your** tattoo: import it into `flashes/private/<name>/` (ignored by git), keep the author credit
required by the license, never commit or redistribute it.
