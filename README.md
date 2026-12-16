<p align="center">
  <img src="docs/assets/icon/buk.svg" width="128" alt="buk icon">
</p>

<h1 align="center">buk</h1>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/github/license/nicolasmondain/buk" alt="License: MIT"></a>
  <a href="https://www.conventionalcommits.org"><img src="https://img.shields.io/badge/Conventional%20Commits-1.0.0-yellow.svg" alt="Conventional Commits 1.0.0"></a>
  <a href="skills/buk/SKILL.md"><img src="https://img.shields.io/badge/works%20with-Claude%20Code-8A2BE2" alt="Works with Claude Code"></a>
</p>

**buk** is a Claude skill that plays a traditional tattooer (American traditional /
old school) in **black, red and white**. With a tattoo machine and transfer paper, it:

- **starts from a real flash** (a library of public domain sheets, or your sketch) and
  **adapts** it to your request (size, text, placement);
- **generates the transfer stencils** — a master stencil, plus one stencil **per needle** or
  **per shading type** — and a **printable sheet** giving, for each stencil, the needle,
  the ink, the machine settings, the hand motion and the mistakes to avoid;
- **guides the session** step by step, from setting up the station to aftercare;
- relies on **video research** (20 tutorials, 6 channels) synthesized into the skill.

<table>
  <tr>
    <td width="50%"><img src="flashes/dagger-heart/dagger-heart_render/montage.png" alt="Dagger and heart: step plate and one stencil per needle"></td>
    <td width="50%"><img src="flashes/diamond/diamond_render/montage.png" alt="Diamond: step plate and one stencil per needle"></td>
  </tr>
</table>

## From your phone: photo in, stencils out

Draw it, photograph it, print it. buk runs in the Claude app (iOS, Android, web), on every
plan, with no zip to upload.

**Once, on claude.ai (web):**

1. **Settings → Capabilities**: turn on **Code execution and file creation**.
2. **Customize → Plugins → Add → Add marketplace**, URL `nicolasmondain/buk`. Leave **Sync
   automatically** on so you get updates.
3. Install the **buk** plugin from that marketplace.

**Then, in the Claude mobile app:** take a photo of your drawing, send it with the placement,
the size and your paper:

> buk, here is my drawing. Forearm, 7 cm wide, thermal paper. Make me the stencils per needle.

buk turns the photo into a black / red / white flash, then hands back:

- the **master stencil** (the one that goes on the skin) and **one stencil per needle and ink**,
  as PNGs at real size (300 dpi), ready for your stencil printer's app;
- the **printable sheet** (`sheet.html`, A4 at 1:1, which Claude hands back as a PDF on
  request): run order, needle, ink, settings and hand motion for each stencil, and a 50 mm
  ruler to check the print;
- the order of work in the chat.

Print at **100 %** (no "fit to page"), measure the 50 mm ruler, and transfer. Only send your own
drawings or public domain sheets: buk does not import someone else's tattoo or a living artist's
flash (see [`IMPORT.md`](skills/buk/references/IMPORT.md)).

## Install in Claude Code

In Claude Code (2.1.275 or later):

```
/plugin install buk --marketplace nicolasmondain/buk
```

On an older version: `/plugin marketplace add nicolasmondain/buk`, then `/plugin install buk@buk`.
Then just ask: "buk, I want an 8 cm old school rose on the calf", or `/buk:flash rose, 8 cm, calf`.
Python ≥ 3.9 is enough for stencils and the sheet; the visual check of a flash and PNG stencils
need librsvg (or cairosvg, or Chrome); importing drawings needs OpenCV, numpy and pillow.

> ⚠️ buk does not replace an apprenticeship. It enforces hygiene (sterile single-use
> cartridges, barrier film, glove protocol), refuses risky cases and reminds you of the legal
> framework (in France: 21-hour hygiene training and declaration to the regional health agency
> (ARS) to tattoo other people). Red is the most allergenic pigment: a patch test is
> recommended. See [`SAFETY.md`](skills/buk/references/SAFETY.md).

---

## All commands

Claude Code commands — all prefixed `buk:`. The plugin ships `/buk:flash`, `/buk:import`,
`/buk:stencils`, `/buk:session` and the `buk` agent; the research commands and agents work from a clone:

| Command | What it does |
|---|---|
| `/buk:flash rose and dagger, 10 cm, forearm` | Starts from the closest classic (or an import), adapts it, validates it, critiques it visually, shows the preview |
| `/buk:flash edit rose: MOM text on the banner` | Touches up the existing SVG |
| `/buk:import sketch.jpg` | Converts a real drawing into a buk flash (rights checked) |
| `/buk:stencils rose both --machine rotary` | Stencils + printable sheet + session sequence |
| `/buk:session rose` | Guides the session, one step at a time |
| `/buk:research` · `status` · `web` · `synthesis` | Video research (harvest → notes), web research on the remaining gaps, synthesis into the skill |
| `/buk:design-research` | Analysis of reference images (principles, never copying) |

Agents: `buk` (the tattooer), `buk-transcript-miner`, `buk-web-scout`, `buk-synthesis`, `buk-flash-analyst`.
Make targets: `make buk-help` lists them all (`buk-link`, `buk-test`, `buk-demo`,
`buk-classics`, `buk-motifs`, `buk-package`, `buk-research-list`, `buk-research-fetch`,
`buk-coverage`, `buk-clean`).

## From flash to skin

```mermaid
flowchart TD
    A["Request<br/>“MOM swallow, 7 cm, forearm”"] --> B{"Is there a<br/>close classic?"}
    B -- yes --> C["Copy assets/classics/…svg<br/>into flashes/&lt;name&gt;/"]
    B -- "no, I have a drawing" --> D["/buk:import<br/>buk_flash_import.py"]
    B -- "no, simple element" --> E["Parts in assets/components/<br/>(banner, lettering, drops…)"]
    C --> F["Adapt: Flash.from_svg<br/>mask_shape + lettering"]
    D --> F
    E --> F
    F --> G["buk_validate.py<br/>contract, palette, needles"]
    G --> H["buk_render.py<br/>preview · 2 cm thumbnail · values · steps"]
    H --> I{"Visual critique<br/>CRITIQUE.md"}
    I -- "flaws" --> F
    I -- "OK (≤ 3 rounds)" --> J["/buk:stencils<br/>buk_stencil.py"]
    J --> K["stencil-master.svg<br/>+ per needle / per technique"]
    J --> L["sheet.html A4 1:1<br/>settings · motion · mistakes"]
    J --> M["sequence.json"]
    K --> N["Print at 100 %<br/>(mirror depending on paper)"]
    M --> O["/buk:session"]
    L --> O
```

### Real example (end-to-end run)

"The FRIENDS swallow from the sheet, but with MOM":

```python
import sys; sys.path.insert(0, "skills/buk/assets/components")
from buk_components import Flash
from buk_classics import lettering
f = Flash.from_svg("skills/buk/assets/classics/swallow_friends.svg")
f.mask_shape("M27 67.5 L40 70.5 L53 77.5 L62 78.5 L63.5 82.5 L58 85 L46 81.5 L33 77 L26.5 73.5 Z")
lettering(f, "MOM", 46.5, 77.6, 6.2, ang=24)
f.write("flashes/swallow-mom/swallow-mom.svg")
```

```bash
python3 skills/buk/scripts/buk_validate.py flashes/swallow-mom/swallow-mom.svg
python3 skills/buk/scripts/buk_stencil.py flashes/swallow-mom/swallow-mom.svg --by both --machine rotary
```

## The stencils

| Output | Role |
|---|---|
| `stencil-master.svg` | the stencil to apply: solid lines, dotted zone boundaries, W/P/K/R/H codes |
| `stencil-needle-<needle>-<ink>.svg` | everything done with one cartridge |
| `stencil-technique-<technique>.svg` | everything done with the same motion (lining, whip, solid black…) |
| `sheet.html` | printable A4 at 1:1 scale: preview, run order, equipment, one page per stencil with settings (voltage, stroke, needle hang), motion, success criterion, mistakes |
| `sequence.json` | session order for the agent |

Options: `--by needle|technique|both`, `--machine pen|rotary|coil`, `--scale 1.2`, `--mirror`.
The paper decides the mirroring: thermal or hectograph → no mirror; inkjet applied face down
on the skin → `--mirror` ([`STENCILS.md`](skills/buk/references/STENCILS.md), with application and a
[short history of the stencil](skills/buk/references/STENCIL_HISTORY.md)).

## The session

```mermaid
flowchart LR
    P0["Station<br/>film, gloves,<br/>black / light caps"] --> P1["Skin<br/>shave, disinfect,<br/>stencil, dry"]
    P1 --> S1["1 · Outline<br/>RL11 · ≈ 8 V"]
    S1 --> S2["2 · Inner lines<br/>RL5–7"]
    S2 --> S3["3 · Whip<br/>RM9 · 5–7 V"]
    S3 --> S4["4 · Solid black<br/>RM13"]
    S4 --> S5["5 · Red<br/>new cartridge"]
    S5 --> S6["6 · White<br/>last"]
    S6 --> F["Aftercare<br/>+ touch-up 4–6 wks"]
```

The settings come from [`techniques.json`](skills/buk/assets/techniques.json), sourced from the
video research ([`SOURCES.md`](skills/buk/references/SOURCES.md)); placement and pain by zone
are in [`PLACEMENT.md`](skills/buk/references/PLACEMENT.md).

## Importing real drawings

```mermaid
flowchart LR
    I["Image<br/>(CC0 sheet, sketch)"] --> P["Reference paper<br/>(median color)"]
    P --> T["Pen line<br/>black-hat → skeleton<br/>→ joins → smoothing"]
    P --> C["Colors relative<br/>to the paper"]
    T --> L["lining RL5<br/>0.8 mm"]
    T --> S["Silhouette<br/>bold-line RL11"]
    C --> R["Regions closed<br/>by the lines"]
    R --> Z["red → solid-red<br/>black/green → solid-black<br/>blue → whip"]
    L & S & Z --> V["SVG to the buk contract"]
```

We only import what we have the right to use: public domain (CC0), your own drawings. Images
from blogs, Pinterest or living artists are for **analysis**, never for copying; a stock image
goes in `flashes/private/` (ignored by git). Details:
[`IMPORT.md`](skills/buk/references/IMPORT.md), sources:
[`SOURCES_CC0.md`](research/design/SOURCES_CC0.md).

## The video research

```mermaid
flowchart LR
    SRC["sources.yaml<br/>10 channels, 11 queries"] --> LIST["harvest.py list<br/>catalog"]
    LIST --> FETCH["harvest.py fetch<br/>transcribes first what<br/>covers missing themes"]
    FETCH --> MINE["buk-transcript-miner<br/>1 paraphrased note / video"]
    MINE --> COV{"coverage.py<br/>themes saturated?<br/>novelty &lt; 15 %?"}
    COV -- no --> FETCH
    COV -- "yes → STOP" --> SYN["buk-synthesis<br/>seed → sourced"]
    SYN --> SK["techniques.json · needles.json<br/>MACHINE · TECHNIQUES · SOURCES"]
```

Status: **20 videos, 6 channels, 135 claims, synthesis done** — every technique has
status *sourced*. Transcripts stay local (`.gitignore`); the repo only holds
paraphrased notes, with a link to each video.

## Drawn parts (fallback) and visual critique

For a simple element that does not exist in a real flash, buk has parametric parts
(`skills/buk/assets/components/`: banner, block lettering A–Z/0–9, drops,
nautical star, horseshoe, dice, cards, anchor, skull, heart, dagger, panther, snake,
flames, web, ship, lighthouse, pin-up) and grammar sheets per motif
(`references/motifs/`). Before showing anything, it **looks** at its drawing
(`buk_render.py`: preview, 2 cm thumbnail, value map, step plate) and corrects it.

## Overview

```mermaid
flowchart LR
    subgraph Sources["Sources"]
        CC0["CC0 sheets<br/>Smithsonian"]
        YOU["Your sketches"]
        YT["YouTube tutorials<br/>(20 videos, 6 channels)"]
        BLOGS["Blogs / guides<br/>(analysis only)"]
    end
    subgraph Skill["skills/buk — the skill"]
        LIB["assets/classics<br/>12 real flashes"]
        REF["references/<br/>technique, safety,<br/>placement, motifs"]
        DATA["techniques.json<br/>needles.json"]
        SCR["scripts/<br/>import · validate · render · stencils"]
    end
    subgraph Output["What you get"]
        SVG["SVG flash (mm)"]
        CAL["Stencils<br/>master · per needle · per technique"]
        SHEET["sheet.html A4 1:1"]
        SEQ["Guided session<br/>step by step"]
    end
    CC0 -->|buk_flash_import| LIB
    YOU -->|buk_flash_import| SVG
    YT -->|/buk:research| DATA
    YT --> REF
    BLOGS -->|/buk:design-research| REF
    LIB --> SVG
    SCR --> SVG
    SVG -->|buk_stencil| CAL
    CAL --> SHEET
    DATA --> SHEET
    SHEET --> SEQ
    REF --> SEQ
```

## Working from a clone

```bash
git clone https://github.com/nicolasmondain/buk && cd buk
make buk-link        # links the skill for Claude Code (.claude/skills/buk)
make buk-test        # end-to-end tests
make buk-demo        # regenerates the example flash and its stencils
open flashes/dagger-heart/stencils/sheet.html
```

| Need | Install |
|---|---|
| Validation, stencils, sheet | nothing: Python ≥ 3.9, standard library |
| Importing real drawings (`buk_flash_import.py`) | `pip install -r requirements-trace.txt` (OpenCV, numpy, pillow) |
| PNG rendering for visual critique (`buk_render.py`) and PNG stencils (`buk_stencil.py --png`) | `brew install librsvg` (or cairosvg, or Chrome) |
| Video research | `pip install -r requirements.txt` (yt-dlp, pyyaml) |

## Tree

```
buk/
├── skills/buk/                  ← the skill (what gets installed in Claude)
│   ├── SKILL.md                 entry point: role, workflow, when to read what
│   ├── references/              safety, placement, technique, stencils, motifs, sources
│   ├── assets/
│   │   ├── classics/            12 real CC0 flashes to the buk contract
│   │   ├── components/          parametric parts (+ Flash.from_svg for touch-ups)
│   │   ├── techniques.json      settings + motions per technique (sourced)
│   │   └── needles.json         catalog of configurations
│   └── scripts/                 buk_flash_import · buk_validate · buk_render · buk_stencil …
├── research/                    video research (notes, coverage) and design (CC0, analyses)
├── .claude-plugin/              plugin and marketplace manifests (/plugin install buk)
├── .claude/
│   ├── agents/                  buk · buk-transcript-miner · buk-web-scout · buk-synthesis · buk-flash-analyst
│   ├── commands/buk/            /buk:flash · import · stencils · session · research · design-research
│   └── skills/buk → ../../skills/buk
├── flashes/                     your flashes (private/ not versioned)
└── tests/                       end-to-end tests
```

## Installing the skill in claude.ai / Claude Desktop

Add the marketplace `nicolasmondain/buk` (see [From your phone](#from-your-phone-photo-in-stencils-out)).
To try a local change before pushing it, upload the skill as a zip instead:

```bash
make buk-package     # → dist/buk.zip (skill + library of classics)
```

Then **Customize → Plugins → Add → Upload plugin** `dist/buk.zip` (code execution enabled).

## License

Code under the MIT license. Library flashes: sheets from the Smithsonian American Art Museum,
CC0. Research notes cite their sources; the reference videos and images remain the
property of their authors.
