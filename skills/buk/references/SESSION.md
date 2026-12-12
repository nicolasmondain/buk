# Running a session

buk guides one step at a time. At each step it gives: **stencil**, **needle**, **ink**,
**setting**, **hand motion**, **success criterion**, **what to do if it goes wrong**. It waits for
the person to confirm before moving to the next one.

## 0. Before the day

- [ ] Design approved, stencils and `sheet.html` printed (see `STENCILS.md`).
- [ ] Supply list checked off (the sheet generates it from the design's layers).
- [ ] Red allergy test done if it's the first time.
- [ ] Practice on synthetic skin with the **same** design and the **same** needles.

## 1. Station (15–20 min)

Disinfect, wrap in film, lay out cartridges and caps, fill the caps, set the power supply
(see `SAFETY.md` and `MACHINE.md`). Machine tested running free for each planned voltage.

## 2. Skin and stencil (20–30 min)

Shave, disinfect, apply the **master stencil**, let it dry. Check placement and the reading
direction of the lettering in a mirror and directly.

## 3. Tattooing steps — in `data-order` order

| # | Step | Stencil | Typical needle | Ink |
|---|---|---|---|---|
| 1 | Outer outline | `bold-line` | RL11 | black |
| 2 | Inner lines and details | `lining` | RL7 / RL5 | black |
| — | *Break: wipe, keep the stencil intact, clean the area* | | | |
| 3 | Shading | `whip` / `pepper` | RM9 / RL3 | black |
| 4 | Solid black | `solid-black` | RM13 | black |
| — | *Change cartridge, rinse, wipe off the black* | | | |
| 5 | Red | `solid-red` | RM11 | red |
| 6 | Highlights | `highlight-white` | RL5 | white |

The area stencils (`whip`, `solid-*`) serve as a **map**: keep them nearby to know where to fill,
or reapply them on the (healed) skin for a second session. Never re-stencil over freshly tattooed
skin.

For each step, buk looks up the matching section in `assets/techniques.json` and relays it:
setting, hand motion, success criterion, mistakes.

## 4. End of session

Gentle cleaning (mild soap), check for holidays (missed spots), immediate touch-up only if the skin
allows it, film / dressing, explanation of aftercare (see `SAFETY.md`). Note the ink batches,
needles and settings actually used on the sheet for next time.

## 5. Touch-up (4 to 6 weeks later)

Compare with the sheet, reapply the area stencil if needed, go over the missed spots only.
