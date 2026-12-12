# Bestiary, nautical and pin-up

Pieces in `assets/components/buk_bestiary.py`; sheets `flashes/_motifs/bestiary.svg` and
`marine_pinup.svg`. Shared tools: `curve()` (chain of Bézier curves → points), `band()` (body of
variable thickness along a curve), `poly()`.

## Lesson from v2: why v1 looked like "a child's drawing"

The v1 panther and snake were readable but naive: simple geometric shapes, no inner drawing,
silhouettes made of straight segments, a single line weight everywhere.
A traditional flash holds up through **the density of the inner drawing** and **hierarchy**:
- **structured texture**: fur in small open-skin strokes, feathers one by one, scales;
- a **smoothed outline** (`smooth()`) with **sharp points** in the right places (tufts, ears,
  claws), never straight segments;
- two line weights: outline of the masses in RL11, details (feathers, scales) in RL7/RL5;
- clean **overlaps**: `Flash.mask_shape(d)` erases the lines behind.
Before delivering an animal, compare with v1 (before/after sheet): if the inner drawing doesn't
describe the material (fur, feather, scale), it isn't finished.

## Panther — `panther(f, cx, cy, h)`
- Head facing forward, snarling. Smoothed silhouette with **pointed cheek tufts**, flattened ears
  with red insides and fur.
- Black subject read through its negative spaces: **fur** (chevrons on the forehead, radiating
  strokes on the cheeks), **brows plunging towards the nose** (anger), slit-pupil eyes, **snarl
  wrinkles** on the bridge, nose outlined in skin, pads as dots, whiskers that overflow.
- Big red mouth shaded towards the throat, upper and lower fangs, incisors.

## Eagle
Removed (too complex for a clean point-by-point render). For an eagle, start from a real imported
flash (`buk_flash_import.py`) and simplify it.

## Snake — `snake(f, cx, cy, h, flip)`
- S-shaped body built with `band()`. **Continuous skin belly, ladder scales**; coral bands (wide
  red, black, skin, black) **on the back only**.
- **Head in profile** at the end of a turning neck (a head seen from above reads poorly): smoothed
  jaws, red mouth, white fangs, brow, eye, nostril, forked tongue sticking out.

## Flames — `flames(f, cx, cy, width, height, n)`
- A **single silhouette** of undulating tongues, tips curled outwards, the tallest in the center;
  one inner tongue per flame; black whip rising from the base.
- Used as a background (heart in flames, skull in flames): place the flames first, the subject next.

## Spider web — `web(f, cx, cy, r, opening=360)`
- Spokes + rings **sagging towards the center**, fine lines; black spider hanging from a thread.
- `opening=180` or `90` (with `ang0`) for an elbow or shoulder web.

## Ship — `ship(f, cx, cy, length)`
- Black hull with **open-skin gun ports**, **red rail stripe** (left open in the black, otherwise it
  disappears), three masts, three square sails per mast billowing with whip on the windward side,
  red pennants at the top, scrolling waves and a light sea (no rectangular block).
- Sails on neighboring masts must not touch.

## Lighthouse — `lighthouse(f, cx, cy, h)`
- Tapered tower with **red / skin bands**, shadow on the right side, black gallery and dome, lantern
  in skin with a white highlight, beams as lines, black rocks with negative space, waves.

## Pin-up — `pinup(f, cx, cy, h, flower=True)`
- Head-and-shoulders portrait, **clothed**: buk draws the classic pin-up of sailor flash sheets
  (curled hairstyle, red lipstick, rose in the hair), never nudity or a suggestive pose, and never
  the portrait of a real person.
- Black hair with open-skin curls, face in skin under the bangs, lowered eyelids with lashes, red
  lips with a reflection, rose cut out of the black of the hair (otherwise the black covers it).

## Common rule

Any red element placed on a black mass must be **left open** in the black (a hole in the black
zone): the layers stack red → shading → black, so a red under a black disappears.
Defect seen twice (ship's rail stripe, pin-up's rose).
