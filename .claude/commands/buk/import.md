---
description: Converts a real drawing (public domain sheet, your sketch) into a buk flash
argument-hint: "<image> [x0 y0 x1 y1] [width mm] [title] [--origin own|cc0|licensed|stock|analysis] [--private]"
---

Arguments: $ARGUMENTS

`<skill>` is the buk skill's folder: `skills/buk` in the buk repo; installed as a plugin,
`${CLAUDE_PLUGIN_ROOT}/skills/buk`.

1. Check the rights: public domain (CC0), the person's own drawing, or a license that allows it.
   An image from a blog, Instagram, Pinterest or a living artist is not imported (analysis
   only). A stock image (Magnific/Freepik…) goes in `flashes/private/<name>/`,
   never in the repo (see `<skill>/references/IMPORT.md`).
   `--origin <value>` is the person's answer, given up front: do not ask again, apply it.
   | `--origin` | Meaning | What happens |
   | --- | --- | --- |
   | `own` | the person's own drawing | import into `flashes/<name>/` |
   | `cc0` | public domain sheet | import into `flashes/<name>/` |
   | `licensed` | flash bought with a usage license | import into `flashes/<name>/` |
   | `stock` | stock image (Magnific/Freepik…) | import into `flashes/private/<name>/`, never committed |
   | `analysis` | protected image (blog, Instagram, Pinterest, living artist) | no import: principles only, stop after step 2 |
   Any other value, or no `--origin`: ask. The declared origin never overrides what the image
   shows: a visible signature, watermark or a source URL from a blog or a living artist is
   treated as `analysis`, and you say so.
   `--private`: the flash goes in `flashes/private/<name>/` (ignored by git: outside the buk repo, write
   `flashes/private/.gitignore` containing `*` first) instead of
   `flashes/<name>/`; use that folder in every path below. `--origin stock` implies `--private`.
2. If no crop is given, look at the image (reduced to 1000 px with a grid) and propose
   the motif's bounding box.
3. `python3 <skill>/scripts/buk_flash_import.py <image> --crop x0 y0 x1 y1 --width-mm <W>
   --title "<title>" -o flashes/<name>/<name>.svg`
4. `python3 <skill>/scripts/buk_validate.py flashes/<name>/<name>.svg`, then
   `python3 <skill>/scripts/buk_render.py flashes/<name>/<name>.svg` and look at the result next
   to the original. Fix (lettering to redo, wrongly colored zones) following `IMPORT.md`.
   Broken lines, an empty flash or a black blot (flat digital artwork, thick lines, a small
   capture): trace it instead, `python3 <skill>/scripts/buk_trace.py <image> --width-mm <W>
   --title "<title>" --out flashes/<name>/<name>.svg`, then validate and render again.
5. Offer `/buk:stencils <name>`.
