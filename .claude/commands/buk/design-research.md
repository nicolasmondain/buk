---
description: Develops buk's artistic sense from old school blogs and images
argument-hint: "[collect|analyze|apply]"
---

Mode: `$ARGUMENTS` (empty = `collect` then `analyze`).

## collect
1. Read `research/design/sources_design.yaml`. For each priority 1 then 2 source, open the
   page (WebFetch) and spot the useful images (construction steps, shading diagrams,
   sharp photos of traditional tattoos, ideally healed).
2. Download them (curl) into `research/design/images/` with a descriptive name
   (`t101-rose-step6.jpg`) and add a line `name ; image url ; page url` to
   `research/design/images/sources.txt`. 30 images maximum per session. This folder is not
   versioned: these are their authors' images.
3. Note in 3–5 lines per page the written principles (rephrased) in
   `research/design/notes/_pages.md`.

## analyze
Run the **buk-flash-analyst** agent in batches of 3–4 images, several batches in parallel. Then
display `research/design/SYNTHESIS.md`.

## apply
For each proposal in `SYNTHESIS.md` approved by the person: modify the motif sheet and/or
the part in `assets/components/buk_components.py`, regenerate the motif's plate, run the
loop from `skills/buk/references/CRITIQUE.md` (buk_render.py + look at the images) and show
the before/after.
