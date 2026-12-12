---
description: Converts a real drawing (public domain sheet, your sketch) into a buk flash
argument-hint: "<image> [x0 y0 x1 y1] [width mm] [title]"
---

Arguments: $ARGUMENTS

1. Check the rights: public domain (CC0), the person's own drawing, or a license that allows it.
   An image from a blog, Instagram, Pinterest or a living artist is not imported (analysis
   only). A stock image (Magnific/Freepik…) goes in `flashes/private/<name>/`,
   never in the repo (see `skills/buk/references/IMPORT.md`).
2. If no crop is given, look at the image (reduced to 1000 px with a grid) and propose
   the motif's bounding box.
3. `python3 skills/buk/scripts/buk_flash_import.py <image> --crop x0 y0 x1 y1 --width-mm <W>
   --title "<title>" -o flashes/<name>/<name>.svg`
4. `python3 skills/buk/scripts/buk_validate.py flashes/<name>/<name>.svg`, then
   `python3 skills/buk/scripts/buk_render.py flashes/<name>/<name>.svg` and look at the result next
   to the original. Fix (lettering to redo, wrongly colored zones) following `IMPORT.md`.
5. Offer `/buk:stencils <name>`.
