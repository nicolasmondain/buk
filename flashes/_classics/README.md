# Library of classic flashes

Real traditional flashes from public domain sheets (CC0 — Smithsonian American Art Museum; details in `research/design/SOURCES_CC0.md`), converted to the buk
contract by `skills/buk/scripts/buk_flash_import.py`. The SVGs live in `skills/buk/assets/classics/`
(they ship with the skill in `dist/buk.zip`); this folder only keeps the previews. Starting point for any new flash: copy the
SVG into `flashes/<name>/`, adapt, validate, generate the stencils.

| Flash | File | Status |
|---|---|---|
| Rose | `rose.svg` | ready |
| Swallow FRIENDS | `swallow_friends.svg` | ready (banner text to redo) |
| Swallow | `swallow.svg` | ready |
| Butterfly | `butterfly.svg` | ready |
| Dagger and moon | `dagger_moon.svg` | ready |
| Ship | `ship.svg` | ready |
| Shield heart | `shield_heart.svg` | ready |
| Anchor U.S.N. | `anchor_usn.svg` | ready |
| Cards LUCKY | `cards_lucky.svg` | ready |
| Cross FATHER | `cross_father.svg` | text to redo (`lettering()`) |
| Death before dishonor | `dagger_death.svg` | text to redo |
| Skull DEAD SPORT | `skull_dead_sport.svg` | text to redo |

Regenerate: `python3 research/design/flash_cc0.py` (source images in `research/design/images/`).
