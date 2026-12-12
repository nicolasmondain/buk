# Traditional rose

Piece: `rose(f, cx, cy, r)` in `assets/components/buk_components.py` · leaves: `leaf()`.
Plate: `python3 scripts/buk_plate.py` on a flash that uses it.

## Construction

1. **Scalloped silhouette**, slightly wider than tall: two back lobes with a notch in the middle,
   two side petals with rolled tips, two bottom lobes. Never a circle: a regular outline gives a
   pot or a strawberry (defect seen in buk's v1).
2. **The cup** at the top: back edge + front lip forming an almond-shaped opening. The center is
   made of two nested "C"s, not a mathematical spiral.
3. **The front petals**: two **asymmetric** S-curves wrapping the cup; one ends in a rolled hook.
   Two symmetric curves make a ball (defect in v2).
4. **The lower lip** separates the front petals from the bottom lobes.
5. **The side folds**: a short line running from the rolled tip towards the center.

## Black and shadows

- Bottom of the cup: a **solid black** crescent against the back edge — it's the darkest area of
  the rose; the center must stay readable in front of it.
- Whip **under each lip** and **at the base of each petal**, always on one side of the line only:
  the shadow runs from the line into the petal that passes underneath.
- Density: shadows must count as a **value** in their own right. Test: in `values.png`, they must
  show up as clear black/grey. In buk's v3 they disappeared → lengthen the zones (up to a third of
  the petal) and start in solid black.
- Don't shade both sides of the same line: the form flattens.

## Leaves

Two or three, in **solid black** with a central vein left open in skin and 2–3 short side veins
pointing towards the tip. Attached to the edge of the rose (never floating), fanned outwards; a
smaller leaf at the top breaks the symmetry.

## Color

Solid red over the whole rose. Highlights: a comma on the back left lobe, a stroke on the right
tip (light from the top left). In buk old school: no green, the leaves are black.

## Typical mistakes

Round silhouette · central spiral lost in a black fill · symmetric front petals · timid shadows ·
leaves that float or cover the petals · "fishbone" veins.

## Sources

Principles taken and paraphrased from the traditional drawing guide by
[Tattooing 101](https://tattooing101.com/learn/guides/draw-traditional/) (building from simple
shapes, shadow on one side of the line, white negative space) and its
[traditional shading](https://tattooing101.com/learn/styles/how-to-shade-american-traditional-tattoos/)
guide (background darker than foreground).
