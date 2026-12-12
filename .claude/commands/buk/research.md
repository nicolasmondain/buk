---
description: "YouTube research pipeline → transcripts → notes → skill. Arguments: run (default) | status | synthesis"
argument-hint: "[run|status|synthesis] [batch size]"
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

## synthesis
Run the **buk-synthesis** agent. Then offer (without doing it automatically) to delete
`research/transcripts/` since the notes are now enough.
