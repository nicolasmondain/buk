# Building pieces

All in `assets/components/buk_components.py`. Each piece is placed by a point, a size and an angle;
the `Flash` sorts the paths into the right layers (needle, ink, order).

| Piece | Call | Rules |
|---|---|---|
| Leaf | `leaf(f, cx, cy, length, angle, flip)` | Solid black, central vein + 2–3 side veins left open in skin, pointing towards the tip. Attached by its base to an edge. |
| Drop | `drop(f, cx, cy, s)` | Red, fine outline, white reflection on the light side. In 2–3s, different sizes. |
| Banner | `banner(f, x1, x2, y, h, fold)` | Curved band in skin (for lettering), swallowtail ends offset downwards, folds in solid black, shadow on the band side. Height ≥ 9 mm with lettering. |
| Nautical star | `nautical_star(f, cx, cy, r)` | Each point half black, half red, always in the same direction of rotation. |
| Negative space | `reserve(P(...), x0, y0, ..., x3, y3, w0, w1)` | Tapered band of skin along a curve, to add to a black zone's path (feathers, veins, reflections). |
| Rose | `rose(f, cx, cy, r)` | See `ROSE.md`. |
| Swallow | `swallow(f, cx, cy, L, ang, flip)` | See `SWALLOW.md`. |
| Lettering, text banner | `lettering(...)`, `text_banner(...)` | See `LETTERING.md` (in `buk_classics.py`). |
| Horseshoe, dice, cards, suits, anchor, skull, heart, dagger | see `CLASSICS.md` | In `buk_classics.py`. |
| Panther, snake, flames, web, ship, lighthouse, pin-up | see `BESTIARY.md` | In `buk_bestiary.py`. |
| Touch up an existing flash | `Flash.from_svg(path)` | Reloads an SVG (classic, import) to mask an area and add pieces. |
| Mask | `f.mask(x1, y1, x2, y2)` | Cuts zones and lines under a rectangular element placed in front. |
| Shape mask | `f.mask_shape(d)` | Erases the lines behind under any shape (feathers, jaws…). |
| Smoothed outline | `smooth(P(...), points, tips)` | Curve passing through the points, angular only at the tips. |

## Composing a flash

```python
import sys; SKILL = "skills/buk"  # the buk skill's folder (plugin: ${CLAUDE_PLUGIN_ROOT}/skills/buk)
sys.path.insert(0, f"{SKILL}/assets/components")
from buk_components import Flash, rose, leaf, banner
f = Flash("Rose and banner", 80, 80, placement="forearm")
leaf(f, 22, 50, 18, angle=160); leaf(f, 58, 50, 18, angle=20)
rose(f, 40, 38, 20)
banner(f, 8, 72, 66, 11)
f.write("flashes/rose/rose.svg")
```

Call order = stacking order *within a layer*; between layers, the order is fixed (red, shading,
black, highlights, then lines). For a leaf to go "behind" the rose, place its base on the edge of
the silhouette rather than inside it.

## Coming up

See the end of `CLASSICS.md`. Each new piece = a function + a sheet + a plate validated by the
`CRITIQUE.md` loop.
