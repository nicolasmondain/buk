---
image: t101-shading-petals.png
source: https://tattooing101.com/learn/guides/draw-traditional/
motif: rose
support: healed-skin
measurements: {black: 44.6, red: 7.3, light: 27.7, other: 20.4, line_median_pct: 0.38}
---
Teaching diptych (two photos of healed tattoos annotated with arrows): on the left a
dagger + rose + banner on a forearm, on the right a single rose with leaves on an arm. The
measurements are skewed by the black background of the left photo (44.6% black) and the skin/
photographic setting (20% "other"): do not compare them with flashes.

## Construction
Right rose: scalloped silhouette, spiral heart closed by a cup, two rows of
interlocking petals (a tight inner row around the heart, a wider outer row
whose petals overlap). Silhouette wider than tall, clearly not circular.
Left banner: a band curling over itself; the turn-back is the receding part.

## Line hierarchy
Single outline, bold and even across the design; the inner folds (petal edges,
spiral) use the same line. No decorative line "inside" the petals: the shadow
carries the volume.

## Black and shading
What the arrows point to: the black shadow is placed **on the petal passing underneath**,
stuck to the edge of the petal covering it, and only on that side. Result: each
overlap reads as a plane. Same logic on the banner: the turn-back moving away
from the eye is darkened, the face coming toward us stays light. The shadows are short
(a quarter to a third of the petal) and do not all join: red shows between two
dark areas.

## Color and light
Red on the petal bodies, but the outer edges of the inner-row petals are
lightened (pale pink / skin): light is on the ridges, black in the hollows.
Dark green leaves with a light vein (in buk: solid black + reserved vein); small
yellow "ray" touches behind the rose (in buk: red or remove).

## What buk should keep
- The shadow goes on the plane passing underneath, stuck to the line of the covering plane, never
  on the top plane.
- An element that curls (banner, rolled petal): darken the face moving away.
- Light ridge / dark hollow: each petal has a lightened edge and a shaded base.

## Gap with buk
In `rose()` from `buk_components.py`, the render (`flashes/_motifs/rose_render/preview.svg`) is a
uniform red with very subtle shadows: no lightened petal edge, so the planes
only separate by the line. On the banner, buk puts the tail start in solid black
(good) but does not shade the turn-back along the length of the band.
