---
image: t101-whip-diagram.png
source: https://tattooing101.com/learn/styles/how-to-shade-american-traditional-tattoos/
motif: other
support: flash
measurements: {black: 5.0, red: 0.2, light: 92.1, other: 2.7, line_median_pct: 0.44}
---
Teaching diagram (vector illustration, not a flash): machine in cross-section above a
strip of skin, and the trace left by a whip stroke. Measurements not relevant to style
(light diagram background).

## Construction
A single useful shape: the trace of the motion in the skin, as a **lying comma** — round, full
head on the left (vertical needle entry point), tapered tail curving up to the
right and thinning until it disappears (needle exit at the end of the stroke).

## Line hierarchy
No outline on the comma: the trace is a mass, not a line. What to read is that
the dark/light value comes from the **thickness and density** of the deposit, not from a gray.

## Black and shading
Black is concentrated at the entry (head of the comma, "looks darker") and fades along
the curve ("looks lighter"). The curve is **asymmetric**: short, dense start,
long, drawn-out exit. The gradient is not linear: it stays full over the first third, then
drops fast.

## Color and light
Off topic (diagram). Red only appears on the machine. Keep only this: the skin that
stays visible at the end of the motion *is* the light of the shadow.

## What buk should keep
- A whip is a directed motion: it has a dense head stuck to the line and a tail that fades;
  every `shading` area must have a direction (`direction`), never a gradient without an origin.
- Density profile: full over roughly the first third, then a fast drop to skin — not a
  linear 100% → 0% ramp.
- The exit is curved (arc rising), so the light limit of a whip area is an
  irregular, frayed edge, not a clean line parallel to the outline.

## Gap with buk
`buk_stencil.py` renders a `whip` area with a smooth `linearGradient` (opacity 1 → 0.7 at 35% →
0): the "full then drop" profile is already approximated, but the rendering stays a continuous gray, whereas
the diagram describes a deposit that thins out (see the pepper note). Areas without `direction`
get a dark radial gradient at the edge: that is a whip with no motion direction, to be banned in
the components.
