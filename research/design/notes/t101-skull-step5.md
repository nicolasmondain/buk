---
image: t101-skull-step5.jpg
source: https://tattooing101.com/learn/guides/draw-traditional/
motif: skull
support: flash
measurements: {black: 11.1, red: 0.0, light: 87.5, other: 1.4, line_median_pct: 1.24}
---
## Construction
Clean line laid over the guides (circle + oval from step 2, plus a curved axis cross,
left in light gray). Three-quarter view to the right:
- the dome **overflows** the guide circle upward and to the left; the back of the skull is
  flatter, almost vertical, before turning toward the jaw;
- **near eye socket** large and round, **far eye socket** narrow and tall, squeezed against the
  right edge of the profile; the brow ridge is a separate line above each socket;
- narrow inverted-heart nose, placed between the two sockets but offset toward the far side;
- an arched temporal line (C open to the right) runs from the top of the dome down
  to the cheekbone: it separates the side of the skull from the front;
- a zigzag crack (5-6 angular teeth) on the temple, back-of-head side;
- jaw: ascending ramus visible on the left (marked angle), square chin that does not go past
  the line of the sockets; the bottom edge is slightly wavy;
- a single row of teeth (about 8 visible), tight rounded rectangles, getting smaller
  toward the back; the row is closed by a bite line; at the back, a round hole (missing
  tooth / cheek opening) before the row.

## Line hierarchy
One weight everywhere (outline and details, ≈ 1.25% of the width), in line with the page's
"single liner" rule. The inner lines (brow, temporal line, crack, tooth separations)
are **open**: they do not always meet the outline, which lightens the drawing. No cranial
suture, no anatomical detail beyond these few lines.

## Black and shading
No flat fill at this step: the sockets and nose stay empty (they will be colored later).

## Color and light
Not applicable (line step).

## What buk should keep
- In three-quarter view: near socket **round and large**, far socket **narrow and tall**, nose
  offset toward the far side; the socket asymmetry is what makes the rotation read.
- An arched **temporal line**, from dome to cheekbone, separates side and front:
  it is the only volume line needed.
- Teeth: a single row of rounded rectangles, smaller toward the back, closed by a bite
  line; a black hole at the back breaks the regularity.
- An accident (zigzag crack) on the back-of-head side adds character without loading the face.

## Gap with buk
`skull()` is front-facing and perfectly symmetrical (`for sgn in (-1, 1)`), with no separate
brow ridge, no temporal line, no crack; the teeth are 6 equal boxes (5 straight vertical
separations) between two arcs, with no size reduction toward the back. The
CLASSICS.md sheet only describes the front view.
