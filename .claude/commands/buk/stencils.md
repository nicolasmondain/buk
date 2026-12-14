---
description: Generates a flash's transfer stencils and technical sheet
argument-hint: "<flash name> [needle|technique|both] [--mirror] [--machine pen|rotary|coil] [--scale 1.0] [--private]"
---

Arguments: $ARGUMENTS

`<skill>` is the buk skill's folder: `skills/buk` in the buk repo; installed as a plugin,
`${CLAUDE_PLUGIN_ROOT}/skills/buk`.

1. Find the flash: `flashes/<name>/<name>.svg`, or `flashes/private/<name>/<name>.svg` with
   `--private` (or the given path). The stencils go in the `stencils/` folder next to the flash:
   a private flash keeps private stencils.
2. If the type of transfer paper is not known, ask once (thermal, hand-drawn hectograph,
   inkjet): it decides `--mirror` (see `<skill>/references/STENCILS.md`).
   Also ask for the machine if unknown (pen by default).
3. `python3 <skill>/scripts/buk_stencil.py flashes/<name>/<name>.svg --by <mode> --png --out flashes/<name>/stencils [options]`
   (default mode: `both`; `--png` writes each stencil as a PNG ready to print and needs a
   render engine, see `<skill>/references/STENCILS.md`: without one the script writes
   nothing and says what to install).
4. Summarize: number of stencils, list of cartridges (from `sequence.json`), warnings, and
   the path to `sheet.html` and to the PNG stencils, to print at 100 % (check the 50 mm ruler).
