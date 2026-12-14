# SVG contract for a buk flash

The scripts can only read this format. `buk_validate.py` checks it.

## Root

```xml
<svg xmlns="http://www.w3.org/2000/svg"
     width="80mm" height="100mm" viewBox="0 0 80 100"
     data-buk-title="Dagger and heart" data-buk-placement="forearm">
```

- `width`/`height` in **mm** and `viewBox` in mm: 1 unit = 1 mm. This is what guarantees printing
  at 1:1 scale.
- **Absolute** coordinates in path `d` attributes (M, L, C, Q, H, V, Z in uppercase): the scripts
  compute area centers from the points.

## Layers

Every drawn element lives in a layer `<g>`, a direct child of `<svg>`:

```xml
<g id="outline" data-buk-kind="line" data-technique="lining"
   data-needle="RL11" data-ink="black" data-order="1"> … </g>
```

| Attribute | Values | Role |
|---|---|---|
| `data-buk-kind` | `line` · `zone` | `line` = line to tattoo (stroke); `zone` = area to fill or shade |
| `data-technique` | `lining` · `bold-line` · `whip` · `pepper` · `solid-black` · `solid-red` · `highlight-white` | Key in `assets/techniques.json` |
| `data-needle` | code from `assets/needles.json` (`RL3` … `RL14`, `RS5` … `RS9`, `RM5` … `RM15`, `M7` … `M15`) | Layer's needle |
| `data-ink` | `black` · `red` · `white` | Ink |
| `data-order` | integer ≥ 1 | Order of passes in the session |
| `data-direction` | (optional, `whip` or `pepper`; on the layer or on one element) angle in degrees, 0 = to the right, 90 = downwards | Direction of the fade (dense toward light), drawn as an arrow on the stencil |

Rules:

- `line` layers: elements with `stroke`, `fill="none"`, `stroke-linecap="round"`,
  `stroke-linejoin="round"`. `stroke-width` in mm consistent with the needle
  (see table below).
- `zone` layers: closed elements (`path` ending with `Z`, `circle`, `ellipse`, `polygon`),
  no stroke. A zone sits **inside** the lines: it may extend under the line, never beyond it.
- A `whip` zone has a black `fill`; the preview renders it as a gradient.
- Optional on a zone: `data-label-x` / `data-label-y` to place the stencil's letter code.
- Recommended order: `lining`/`bold-line` (1–2), `whip`/`pepper` (3), `solid-black` (4),
  `solid-red` (5), `highlight-white` (6).
- No `<image>`, no `<text>` in the layers (lettering is drawn as paths),
  no `transform` on layer `<g>` elements (allowed on child elements).

## Line weight ↔ needle (preview)

| Needle | stroke-width (mm) |
|---|---|
| RL3 | 0.6 |
| RL5 | 0.8 |
| RL7 | 1.0 |
| RL9 | 1.2 |
| RL11 | 1.4 |
| RL14 | 1.7 |

## Minimal skeleton

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="60mm" height="60mm" viewBox="0 0 60 60"
     data-buk-title="Heart" data-buk-placement="calf">
  <g id="red" data-buk-kind="zone" data-technique="solid-red" data-needle="RM11"
     data-ink="red" data-order="5">
    <path fill="#C1121F" d="M30 52 C10 38 6 26 12 18 C18 10 27 12 30 20 C33 12 42 10 48 18 C54 26 50 38 30 52 Z"/>
  </g>
  <g id="outline" data-buk-kind="line" data-technique="bold-line" data-needle="RL11"
     data-ink="black" data-order="1">
    <path fill="none" stroke="#111111" stroke-width="1.4" stroke-linecap="round"
          stroke-linejoin="round"
          d="M30 52 C10 38 6 26 12 18 C18 10 27 12 30 20 C33 12 42 10 48 18 C54 26 50 38 30 52 Z"/>
  </g>
</svg>
```

The order of the `<g>` elements in the file is the stacking order of the preview (zones first,
lines on top); the session order comes from `data-order`.
