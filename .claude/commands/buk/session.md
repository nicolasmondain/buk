---
description: Guides a tattoo session step by step from a flash's stencils
argument-hint: "<flash name> [--private]"
---

Flash: $ARGUMENTS

`<skill>` is the buk skill's folder: `skills/buk` in the buk repo; installed as a plugin,
`${CLAUDE_PLUGIN_ROOT}/skills/buk`.

Use the **buk** agent. Read `<skill>/references/SAFETY.md` and
`<skill>/references/SESSION.md`, then `flashes/<name>/stencils/sequence.json` (`flashes/private/<name>/…` with `--private`; generate the stencils
first if they do not exist).

Guide **one step at a time** and wait for the person's confirmation before the next one:
station → skin and stencil → each step of `sequence.json` in order → end of session and aftercare.
At each needle step, give: stencil, needle, ink, setting for their machine, motion,
success criterion, what to do if it goes wrong (from `<skill>/assets/techniques.json`).
Clearly flag the values still at status "seed".
