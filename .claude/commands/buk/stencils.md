---
description: Generates a flash's transfer stencils and technical sheet
argument-hint: "<flash name> [needle|technique|both] [--mirror] [--machine pen|rotary|coil] [--scale 1.0]"
---

Arguments: $ARGUMENTS

1. Find the flash: `flashes/<name>/<name>.svg` (or the given path).
2. If the type of transfer paper is not known, ask once (thermal, hand-drawn hectograph,
   inkjet): it decides `--mirror` (see `skills/buk/references/STENCILS.md`).
   Also ask for the machine if unknown (pen by default).
3. `python3 skills/buk/scripts/buk_stencil.py flashes/<name>/<name>.svg --by <mode> --out flashes/<name>/stencils [options]`
   (default mode: `both`).
4. Summarize: number of stencils, list of cartridges (from `sequence.json`), warnings, and
   the path to `sheet.html` to print at 100 % (check the 50 mm ruler).
