---
image: t101-bird-shading-skin-synth.png
source: https://tattooing101.com/learn/styles/how-to-shade-american-traditional-tattoos/
motif: other
support: fresh-skin
measurements: {black: 26.2, red: 0.0, light: 52.5, other: 21.3, line_median_pct: 0.66}
---
Low-resolution video capture (291 × 142 px) of a tattoo in progress: bird head with hooked
beak and feathers/leaves on the left, needle touching the skin. Low quality: the principles
read, not the details.

## Construction
Simple bird head (round outline, short beak, a spiral scroll under the head); on the left,
leaf/feather shapes already shaded. Reading limited by the resolution.

## Line hierarchy
Single, even black outline on all shapes; the inner scroll is drawn at the same weight as the
outline (consistent with the "one line weight" rule).

## Black and shading
Interesting moment: the tattooer places **isolated black dots** along a line (start of a
peppered whip / packing) — dots of decreasing size leave the outline and spread out. On the
left feathers, the shading already done is **stuck to the outline** on the inner side, dense
against the line and lighter toward the center of the shape, on one side of the line only. The
already shaded part (left) is clearly darker than the head (right): the background is darker
than the subject.

## Color and light
The shadows are blue-gray (dilution/blue, off palette): buk translates them as **black whip
on skin**, with no diluted gray. The head stays bare skin at this stage (the reserve is the light).

## What buk should keep
- The shadow starts exactly on the line, with no band of skin between them.
- The whip reads as dots spreading apart, not as a gray veil: the end of the shadow is
  grainy.
- What is behind (feathers, foliage) is shaded more heavily than the subject in the foreground.

## Gap with buk
The components' `shading` areas are closed shapes starting from the line (e.g. rose: the
crescents are built on the petal curve): sticking to the line is respected in the
geometry. However the preview shows no grain (smooth gradient), and the pepper of
`buk_stencil.py` is a dot pattern **at constant density** (1.2 mm pitch) that does not
make a transition. Blue-gray: no equivalent in buk (strict palette), and that is intended.
