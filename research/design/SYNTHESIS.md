# Design synthesis — session of 2026-11-05

30 images, 9 `buk-flash-analyst` batches, notes in `research/design/notes/` (one per image + `_pages.md`).
Sources: Tattooing 101 (3 pages), Envato Tuts+, Apollo Tattoo, ATS, Tattoodo, Good Graces.

**Unusable or misnamed images** (to collect again):
- `t101-styles-wings.png` — not a wing diagram: healed chest with 5 swallows
  (used as such, useful).
- `apollo-swallow-skin.jpg` — it is an eagle, retouched/generated: off topic.
- `t101-dagger-flash.png` — not a flash: leg covered in small pieces (used as skin).
- `t101-rose-red-skin.png` — same photo as `t101-rose-skin-arm.png` (a neck, not an arm),
  retouched without skin breaks: serves as a measured counter-example.
- `t101design-bird-planes.jpg` — neo-trad: only the principle of planes is kept.

All the numbers below are **starting points**, measured on few images.

---

## Recurring rules (number of images)

### Cross-cutting
| # | Rule | Images |
|---|---|---|
| T1 | **A single line weight**; hierarchy comes from closed/open lines and overlap, never from thickness | 9 (rose 1-3-6, skull 5, swallow 2-5-8-11) |
| T2 | **One line = one shaded side only**; the shadow starts right at the line, on the side of the plane passing underneath, with no skin gap | 8 (shading ×4, whip, bird-synth, planes, rose-6) |
| T3 | **Background darker than the subject, foreground lightest** | 6 (rose-shading 1-2-3, bird-synth, planes, rose-skin) |
| T4 | **Whip = a directed motion**: solid black ~⅓ against the line, quick falloff, grainy end — not a gray haze | 4 (whip, bird-synth, tuts shading, skull 8) |
| T5 | **Skin breaks = lasting highlights**; a piece without skin breaks turns into a blob as a thumbnail (aim for ~15–20 % light) | 5 (rose-skin ×2, rose-6, design-rose, tuts-red) |
| T6 | **Solid black subject modeled by thin skin breaks**, never black line on black; metal = half black / half light on either side of the edge | 3 (panther, daggers ×2) |
| T7 | **Red in concentrated touches** (throat, mouth, tip, edges); the piece must read in black alone | 5 (daggers ×2, panther, tuts-red, styles-wings) |

### Rose (8 images: steps 1-3-6, design-rose, shading ×4, skin ×2)
- R1 Built in two zones: corolla r + bud ~0.4 r; 5–6 uneven outer petals,
  edge in 2–3 bumps, joins that turn in toward the bud. (4)
- R2 Shadow at the base of each petal, against the bud (black → red → skin at the free edge). (6)
- R3 **Shadow ring broken at each petal join**; otherwise a "black circle". The flaw is
  judged by where the black is, not how much (shading 2 vs 3: only +1.7 pt of black). (4)
- R4 The bud / heart stays the lightest value. (5)
- R5 **Skin-break band along the rolled edge** of each outer petal (wider at the top of the
  roll), not an isolated comma; rolled edge as a double line. (4)
- R6 Black leaves (darker than the flower), veins as skin breaks; cut stem + tendril
  optional. (3)

### Swallow (11 images: steps 2-5-8-11, styles-wings, styles-tail, tuts ×3, + pages)
- H1 **Near wing in front of the belly, far wing behind the back**, same attachment point. (5)
- H2 **Wings longer than the body** (≈1.3× on the diagram, up to ~2.5× on skin), far wing
  foreshortened. (6)
- H3 Wing in 3 bands: skin edge along the leading edge → coverts (scallop of 3 bumps) →
  4–5 **pointed** flight feathers, parallel, decreasing, open, spaced ≥ 3 line widths. (7)
- H4 Dense black at the root (back, attachment), whip toward the tips — no uniform black. (4)
- H5 Pose on a **rising diagonal** (~35–40°) rather than horizontal. (4)
- H6 Tail: two thin streamers, as long as the body, deep fork, upper streamer longer;
  any details only in the fork, solid tips. (6)
- H7 Throat cut in a double bump ("lips"); cheek as a skin crescent with a spiral toward
  the eye. (7)
- H8 Group of 3: same scale, triangle around a void, one bird flipped, varied poses. (3)

### Skull (3 images)
- C1 Two masses: sphere + facial oval (≈⅔ / ⅓); offset oval = three-quarter view.
- C2 Three-quarter view: near socket large and round, far one narrow, offset nose.
- C3 Few inner lines: temporal line + brows, open; teeth in one decreasing row
  with one irregularity; zigzag crack on the back of the head.
- C4 Crown-shaped shadow from the outline, center of the face left as skin.
- C5 Crossed bones: only the 4 ends stick out, the skull hides the center of the X.

### Dagger / heart / panther (3 images)
- D1 Pierced subject **in front of** the blade, the blade comes out on the same axis; dagger
  along the limb's axis, subject at one third.
- D2 Guard legible from a distance (scrolls or balls + ring), ≥ 4–6× the blade width;
  red tip, marked pommel.
- D3 Pierced heart tilted 15–30° relative to the blade, 3–5 drops in a fan.
- P1 Crawling panther: black S-shaped body, red mouth, fangs and claws as skin breaks,
  skin-break glints on shoulder and thigh.

---

## Gaps found in buk today
- `rose()`: back edge of the cup shaded **on both sides** (`black-fine` below + `shading`
  zone dir −90 above); shadow zones under the lip and S-shaped petals that meet
  toward (±0.42; −0.36) → ring if densified. Red rose almost uniform, timid shadows.
  Top-right leaf detached from the flower, left/right leaves symmetrical.
- `swallow()`: horizontal profile, both wings behind the body, wings shorter than the
  body, rounded scallops on the trailing edge ("cloud"), wings black all the way to the tips,
  `tail_feathers` skin breaks all the way to the tip (tail in 4 blades), oval throat.
- `skull()`: forced symmetry (`for sgn` loop), `ang` only rotates in the plane.
- `buk_stencil.py`: `whip` preview = smooth gradient (gray haze); `#pepper` at constant density.
- `Flash.mask`: rectangles only (blocks "blade behind the subject", already requested for the
  snake in BESTIARY.md).

---

## Proposals (to validate one by one)

### Priority A — fixes a visible flaw
1. **Rose — shadows** (`buk_components.py:rose`, `ROSE.md`): remove the `shading` zone above
   `back`; shorten the neighboring zones to leave a ~0.05 r gap at each join;
   shadow at the base of each outer petal on the bud side; bud left light. Add to the
   typical mistakes "continuous shadow ring" and "black on the heart". *(R2, R3, R4, T2)*
2. **Rose — edge skin breaks**: replace the two spot highlights with a skin-break band
   along the free edge of each outer petal; rolled tips as a double line. Starting
   target: light ≥ 15 % in the flower + thumbnail test passed. *(R5, T5)*
3. **Rose — leaves**: attach the floating leaf to the silhouette or the stem, break the
   left/right symmetry, leaves darker than the flower. *(R6, T3)*
4. **Swallow — structure** (`buk_components.py:swallow`, `SWALLOW.md`): lower wing
   drawn in front of the belly; wings ≈1.3× the body; trailing edge in 4–5 pointed flight
   feathers; skin edge along the leading edge; black at the root + whip toward the tips; remove
   `tail_feathers` (or stop them at the fork); upper streamer longer; double-bump throat. Default
   pose on a rising diagonal. Typical mistakes: "both wings behind the body", "trailing
   edge in lobes", "uniformly black wings", "details all the way to the tail tips". *(H1–H7)*

### Priority B — enriches the references without changing the parts
5. **`OLD_SCHOOL_DESIGN.md` + `DESIGN_CHECKLIST.md` + `CRITIQUE.md`**: whip profile (T4),
   three-plane rule (T3), "one line = one shaded side" (T2), black subjects through skin breaks
   (T6); checkboxes "background darker than the subject" and "no skin gap between line and shadow";
   flaws "whip as haze" and "background lighter than the subject".
6. **`CLASSICS.md`**: skull (C1–C5) and dagger/heart (D1–D3); **`BESTIARY.md`**: grammar
   of the crawling panther (P1).

### Priority C — new capabilities (more code)
7. **Grainy whip preview** (`buk_stencil.py`): dot mask with decreasing density along
   `direction`; `pepper` as a gradient. + `buk_validate.py` warning if a `whip` zone has
   no `data-direction`.
8. **Skull** (`buk_classics.py:skull`): parameters `view='front'|'three_quarter'`,
   `gaze='black'|'red'`, `crack`, missing tooth; new part `crossed_bones()`.
9. **Dagger** (`buk_classics.py:dagger`): `guard='straight'|'scrolls'|'balls'`, red tip,
   pommel; `heart(dark=True)`. "Piercing dagger" composition once `Flash.mask`
   is extended to a path mask.
10. **Swallow — options**: `pose`, `tail`, `red_belly`; group of 3 in the example
    flash. **Crawling panther** in `buk_bestiary.py`.

After any proposal that touches the code or the flashes: `make buk-test` then `make buk-demo`.

## For the next collection
- Look again for the real wing styles diagram (Tattooing 101) and a real swallow on skin.
- Archives (Tattoo Archive, Fat City Gallery) not processed.
- Remove Holm Studio from `sources_design.yaml` (studio closed).
