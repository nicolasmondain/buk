---
description: Creates or edits an old school flash (black, red, white) from a real flash
argument-hint: "<motif, size, placement, text> [--origin own|cc0|licensed|stock|analysis] [--private] | edit <name>: <change>"
---

Request: $ARGUMENTS

`<skill>` is the buk skill's folder: `skills/buk` in the buk repo; installed as a plugin,
`${CLAUDE_PLUGIN_ROOT}/skills/buk`.

Use the **buk** agent (or follow `<skill>/SKILL.md`, section "Drawing or editing the flash"):

1. **Start from a real flash**: look for the motif in `<skill>/assets/classics/`
   and copy it to `flashes/<name>/<name>.svg`. With
   `--private`, every file of this flash goes in `flashes/private/<name>/` instead (ignored by
   git: outside the buk repo, write `flashes/private/.gitignore` containing `*` first); without it, in `flashes/<name>/`. If the person
   provides a drawing: `/buk:import`, passing on `--private` and `--origin <value>` when they are given (the
   rights question is then already answered). Parts from `<skill>/assets/components/` only for a missing
   simple element. Edit → start again from the existing SVG.
2. Adapt: `Flash.from_svg(...)`, `mask_shape(...)` to erase (old text, detail),
   `lettering(...)` / `text_banner(...)` for text, then `f.write(...)`
   (example in `<skill>/references/IMPORT.md`). Size and placement:
   `<skill>/references/PLACEMENT.md`; tastes: `<skill>/references/PREFERENCES.md`, then
   `flashes/PREFERENCES.md` if present (it wins).
3. `python3 <skill>/scripts/buk_validate.py flashes/<name>/<name>.svg` (0 errors; the
   "Tip" lines are worth considering, not mandatory).
4. Loop from `<skill>/references/CRITIQUE.md`: `python3 <skill>/scripts/buk_render.py
   flashes/<name>/<name>.svg`, look at the 4 images, fix the worst flaws (3 rounds maximum).
5. Show the preview and offer `/buk:stencils <name>`.
