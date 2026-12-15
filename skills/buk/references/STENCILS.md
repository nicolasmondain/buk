# Transfer stencils

History of the stencil (engraved celluloid, charcoal and petroleum jelly, thermofax): `STENCIL_HISTORY.md`.

## What `buk_stencil.py` generates

| Stencil | Content | Use |
|---|---|---|
| **Master** | All lines at their weight + area boundaries in fine dotted lines + letter code | The one you apply to the skin |
| **Per needle** (`--by needle`) | Everything done with the same needle | Work map for each cartridge |
| **Per technique** (`--by technique`) | Everything done with the same shading type | Work map per hand motion |

Letter codes placed at the center of the areas:

| Code | Technique |
|---|---|
| `W` | Whip (black shading) — an arrow shows the direction of the whip if `data-direction` is set |
| `P` | Pepper |
| `K` | Solid black |
| `R` | Solid red |
| `H` | Highlight (white) |

Graphic conventions on the stencil: **solid line** = to be tattooed; **fine dotted line** = area
boundary, not to be tattooed as a line.

## Papers and printing

| Method | Mirror? | buk setting |
|---|---|---|
| Thermal printer + 4-sheet thermal paper | No | Print the stencil PNG (`--png`), the SVG or the sheet page at 100% |
| Hectograph paper, hand transfer (you trace over it with a pen on the white sheet) | No | Print on plain paper, place underneath, trace over |
| Inkjet transfer paper / stencil ink printed face down against the skin | **Often yes** | `--mirror` — check the paper's instructions |

Check rule: if there is lettering, it must read **the right way round on the skin**. Do a test on
paper before the skin.

Printing: always at **100% / actual size** (disable "fit to page"). The sheet includes a 50 mm
check ruler: measure it after printing.

`--png` also writes every stencil as a black on white PNG (300 dpi, resolution recorded in the
file, so it prints at the size of the SVG): the format to send straight to a printer or a phone
app that does not read SVG. It needs a render engine (`brew install librsvg`, or cairosvg, or
Chrome).

## Calibration sheet: what your printer and paper keep

`python3 scripts/buk_stencil.py --calibration --out calibration/` writes
`stencil-calibration.svg` (180 × 140 mm, no flash needed; add `--mirror` if your method needs
it, `--png` for a PNG at real size). Print it at 100%, check the 50 mm ruler, transfer it onto practice skin, let it dry, dab it
once like in a session, then read:

| Block | What to note |
|---|---|
| A · line width | The thinnest line still continuous, along and across the paper feed (a thermal head often treats the two directions differently) |
| B · gap | The smallest gap where two lines stay two lines, for a fine line and for a bold outline |
| C · dotted boundaries | For each of the three patterns buk uses, the thinnest width still readable as dots; the header gives today's width |
| D · codes and arrow | The smallest letter code you can still read |
| E · closed shapes | The smallest circle whose inside stays open |

Write the results in the person's `PREFERENCES.md` (`flashes/PREFERENCES.md` when installed as a
plugin) (date, printer, paper, method): they are measurements of
**your** setup, not sourced values. The web research found no number for the thinnest line or the
smallest gap a stencil keeps; the only established facts are a 203 dpi thermal printer (about
0.125 mm per dot) and that very thin strokes can be lost in thermal printing. The widths buk
draws are at the top of `buk_stencil.py` (`ZONE_DASH`, `GUIDE_DASH`, `CONTEXT_DASH`,
`CODE_SIZES`): change them only once the sheet has shown they do not hold.

## Applying the stencil

1. Skin shaved, disinfected, dry.
2. Transfer solution (stencil primer) in a **thin layer**, wait until it gets tacky.
3. Lay the stencil flat, **press firmly** from the center outwards without sliding.
4. Peel off **slowly starting from a corner**. Translucent transfer paper lets you see, while
   peeling, the areas that didn't take (bubbles, gaps): press back down before it's too late.
5. Let dry 10 to 20 minutes (the more the stencil dries, the better it survives wiping).
6. **Last check before the needle**: placement, angle, size on the actual area, flow with
   neighboring tattoos and the body's curves. This is the last moment when everything can be fixed.
7. Failed or crooked: clean it off (alcohol / soap), wait for the skin to dry, start again.

### Practice

- On synthetic skin, a **stick deodorant** can replace the transfer solution.
- Trace the flash several times by hand (paper, then synthetic skin) before the first stencil:
  muscle memory counts as much as the stencil.
- A plain inkjet print of a line drawing works with stencil fluid; thermal is better as soon as
  the drawing has varied line weights.

Sources: [Colin Tattoo — Traditional tattoo stencils](https://colintattoo.com/traditional-tattoo-stencils/)
(paraphrased) and `STENCIL_HISTORY.md`.

## While tattooing: preserving the stencil

- **Dab** off excess ink rather than rubbing: every rubbing wipe fades the stencil. Only rub where
  the stencil is no longer needed.
- Order the work so you wipe the areas still to be done as little as possible (line first what
  your hand is likely to smudge).
- If the stencil fades or becomes unreadable: tattoo first what you're sure of, with the printed
  reference within reach — never guess.
- **Simple** stencil: the overall shape and the area boundaries, not every dot or every hatch.
  An overloaded stencil becomes unreadable after the first wipe (that's why buk stencils mark
  areas with dotted lines and codes rather than drawing everything).
- Very curved surface: a few slits in the paper help it follow the shape.

## Size and scale

`--scale 1.2` enlarges the whole design (lines included); keep in mind that the stencil's needles
stay those of the sheet: beyond ±25%, buk recommends revisiting the needles (thicker outline for a
large piece, details removed for a small one).
