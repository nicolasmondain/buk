---
image: t101-rose-step6.jpg
source: https://tattooing101.com/learn/guides/draw-traditional/
motif: rose
support: flash
measurements: {black: 19.2, red: 12.7, light: 60.1, other: 8.1, line_median_pct: 1.61}
---
## Construction
The step 3 rose, completed: short thick stem with one thorn, ending in a clean cut
(stem sliced at a bevel), a spiral tendril starting from the stem, three leaves
arranged in a triangle around the flower (one at top left, a large double one on the right, a
small one at bottom left). The flower stays the dominant block; stem and leaves come out from
behind it, never in front. Composition slightly off-center (black center of gravity 0.45,
0.53) because of the leaves.

## Line hierarchy
Bold, constant outline (median 1.61%, p90 1.83%, barely thicker than the construction
steps: the final outline goes over the sketch with the same tool). Leaf veins
finer (central + short arched laterals), the only secondary lines.

## Black and shading
The shadow black is **at the heart of the corolla**: each outer petal is black at its base,
against the bud, and lightens outward. Reading: the flower is hollow, the bud
comes out of the depth. On the bud itself, no black: it is the nearest plane. The shadows
all start from the same side of the line (the side of the petal passing underneath). Leaves: shadow at the
base, along the central vein, light tip.
Watch point (the guide flags it itself): in this visual, the petal shadows
almost join around the bud and form a dark ring; breaks between
areas are needed to avoid the "black donut".

## Color and light
Red over the whole corolla, graded from black (base) to red then to **skin at the petal
edge**: the scalloped edge stays light, which makes each petal read separately. Bud in
yellow with a red spiral at the center and red inner petals; green leaves and stem with
light reserves at the tip. Diffuse light, highlights = reserved edges rather than white
touches.
buk translation: bud yellow → **reserved skin** (or red with reserve); leaf/stem green
→ **solid black** with skin vein and reserved tip; soft gradient → black whip
from the petal base ending in the red, petal edge in reserve.

## What buk should keep
- Shade each outer petal **at its base** (against the bud), the edge stays light:
  black → red → skin from center outward.
- The bud is the nearest plane: no shadow on it, lightest value of the flower
  (in buk: reserved skin or pure red, surrounded by shaded petals).
- Leave a break of red/skin between two neighboring shadows so the heart does not become
  a black ring.
- Stem + tendril + 2 to 3 leaves coming out from behind the flower in a triangle; the cut stem
  and spiral tendril are typical flourishes that anchor the design.

## Gap with buk
`rose()` shades mostly around the cup and the lips, not the base of the outer petals; the
red is solid up to the outline, with no reserve at the petal edge, so the petals do not
separate. No stem, no tendril in the piece. In the `flashes/_motifs/rose_render` preview,
one leaf floats detached at the top right (contrary to ROSE.md) and the other two are
left/right symmetrical.
