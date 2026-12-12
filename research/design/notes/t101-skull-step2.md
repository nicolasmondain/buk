---
image: t101-skull-step2.jpg
source: https://tattooing101.com/learn/guides/draw-traditional/
motif: skull
support: flash
measurements: {black: 5.1, red: 0.0, light: 94.2, other: 0.6, line_median_pct: 1.27}
---
## Construction
Sketch step: two volumes only. A large circle slightly wider than tall for the
cranium, and a smaller oval (about 60% of the circle's width) placed at the bottom,
**offset to the right** and overlapping the bottom of the circle by about a third of its height. This
offset is enough to set up a three-quarter view turned to the right: the face (eye sockets,
nose, jaw) will sit in the oval and the lower right part of the circle, the back of the head staying
on the left. No symmetry axis is drawn at this stage.

## Line hierarchy
A single line, already at final weight (≈ 1.3% of the width), for shapes that will
later be turned light gray as guides. Nothing inside.

## Black and shading
None.

## Color and light
None; white is the background.

## What buk should keep
- Build the skull from **two masses**: cranial sphere + smaller facial oval overlapping the
  bottom of the sphere. The oval's ratio and offset set the orientation (centered = front,
  offset = three-quarter).
- The cranial volume dominates: the face takes only about the lower third of the total height, the
  dome two thirds.

## Gap with buk
`skull()` (buk_classics.py) draws a symmetrical front-facing silhouette in one piece, with no
two-mass logic; there is no three-quarter variant. The `ang` parameter only
rotates the drawing in the plane; it does not change the view.
