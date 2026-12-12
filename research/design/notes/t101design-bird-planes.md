---
image: t101design-bird-planes.jpg
source: https://tattooing101.com/learn/techniques/design/
motif: other
support: fresh-skin
measurements: {black: 35.1, red: 4.9, light: 28.7, other: 31.3, line_median_pct: 0.41}
---
Photo of a swan medallion tattoo, captioned by the page in three planes (foreground:
jewel; middle ground: swan; background: leaves). **Off style**: this is neo-traditional
(variable line weights, soft gradients, realistic gem, orange/turquoise). Only the
principle of planes is kept. The "black 35%" measurement is skewed by the dark photo background.

## Construction
Medallion composition: an oval (red background + pearl chain) behind the swan's head,
an oval pendant overlapping the bottom of the oval, leaves fanning out
behind everything. Each plane **overlaps** the next: overlap sets the order,
not perspective.

## Line hierarchy
Outer outline thicker than the inner details (fine scale feathers): a mark of
neo-trad, not to follow (buk: one line weight in old school).

## Black and shading
The densest black is **at the back**: cast shadow under the low leaves, leaf bases,
inside of the oval on the right side, black hairs/lines radiating behind the
medallion. The swan itself is light (very soft gray) and the jewel carries the strongest
contrast (crisp black outline + white glint). Shadows on one side only: right and bottom of the volumes.

## Color and light
Light from the top left (white glints on the head and gem). Flat red in the background of
the oval, behind the subject, to make it pop. buk translation: orange of the leaves and
beak → red; turquoise gem → solid black with a white highlight; gray swan → bare skin
with a short black whip under the feathers.

## What buk should keep
- Think of each flash in three planes: lightest foreground (skin + highlights), subject in
  skin/red, darkest background (solid black or long whip).
- Plane order is given by overlap (what is in front cuts the line of what is
  behind), never by a difference in line weight.
- Flat red behind a light subject detaches it: red background, subject in skin.

## Gap with buk
buk components have a fixed stacking order per layer (red → shading → black → highlights →
lines) and `f.mask()` to bring an element in front, but no notion of "plane"
modulates the amount of black: a leaf behind a rose gets the same treatment as the rose.
The `ROSE.md` sheet already mentions "darker background", without a numeric rule or tool.
