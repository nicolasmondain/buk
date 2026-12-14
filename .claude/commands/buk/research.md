---
description: "YouTube research pipeline → transcripts → notes → skill. Arguments: run (default) | status | web | synthesis"
argument-hint: "[run|status|web|synthesis] [batch size | theme or question]"
---

Requested mode: `$ARGUMENTS` (empty = `run`, default batch size 5).

## status
Run `python3 research/scripts/harvest.py status` and `python3 research/scripts/coverage.py`,
then summarize in 5 lines: videos cataloged / transcribed / noted, missing themes, verdict.

## run — loop until there is enough material

1. If `research/index.json` does not exist or if `research/sources.yaml` has changed since:
   `python3 research/scripts/harvest.py list`.
2. `python3 research/scripts/coverage.py --quiet` → if the output starts with `STOP`, go
   straight to **synthesis** mode.
3. `python3 research/scripts/harvest.py fetch -n <batch>` (picks first the videos that cover
   unsaturated themes).
4. For each transcript produced and not yet noted (`research/transcripts/<id>.md` without
   `research/notes/<id>.md`), run the **buk-transcript-miner** agent with the id — all in parallel,
   in a single message.
5. When they are done: `python3 research/scripts/coverage.py` and display the table.
6. Go back to step 2. Also stop if `fetch` no longer finds a usable video: then say
   which channels or searches to add to `research/sources.yaml` for the missing
   themes.

Between two rounds, give a one-line progress update (notes, saturated themes, recent novelty).

## web [theme or question] — written sources, for what the videos leave open

1. Without an argument, list the gaps: `python3 research/scripts/coverage.py --json` (themes not
   saturated by the videos, themes with `contradicts`; web notes are counted apart, under `web`),
   the entries still `"status": "seed"` in `skills/buk/assets/*.json`, and the disagreements of `skills/buk/references/SOURCES.md`. Keep
   the 4 most useful and say which.
2. Run one **buk-web-scout** agent per gap, all in parallel, in a single message.
3. When they are done: `python3 research/scripts/coverage.py`, the table (the new notes show in
   its "Web notes" column, not in the stop criterion), then their answers
   merged (stricter safety rules first, then contradictions, then what is still open).
4. Offer **synthesis** mode; do not run it automatically.

## synthesis
Run the **buk-synthesis** agent. Then offer (without doing it automatically) to delete
`research/transcripts/` since the notes are now enough.
