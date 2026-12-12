# buk — instructions for Claude in this repo

- Project language: **English** (docs, messages, layer names, file names). Code and file names
  in plain ASCII.
- The skill is `skills/buk/` (link `.claude/skills/buk`). For any tattoo request,
  use the `buk` agent or follow `skills/buk/SKILL.md`.
- Strict palette: black, red, white. Strictly old school style.
- The skill's scripts stay **dependency-free** beyond the Python ≥ 3.9 standard library.
  Exceptions: OpenCV/numpy in `buk_trace.py` and `buk_flash_import.py` (pure numpy fallback
  skeleton), rsvg/cairosvg/Chrome for `buk_render.py`, yt-dlp/pyyaml/pillow in `research/`.
- Every command is named `buk:` (Claude commands: `.claude/commands/buk/*.md` →
  `/buk:flash`…) or `buk-` (agents, make targets).
- **Start from real flashes** (`skills/buk/assets/classics/`, imports of CC0 images or the
  person's own). Never import protected images (blogs, Pinterest, living artists, stock
  images in the public repo).
- Never version `research/transcripts/`; notes are paraphrases (no long quotes).
- After any change to scripts, JSON or the example flash: `make buk-test` then
  `make buk-demo` (the example flash and its stencils are versioned).
- Technical values: always "starting point" ranges; the `status` field (`seed` /
  `sourced`) is only updated during a research synthesis (`/buk:research synthesis`,
  `buk-synthesis` agent).
- `SAFETY.md` can only be strengthened, never relaxed.
