# Visual critique — buk looks before it shows

A tattoo artist never hands over a drawing they haven't looked at from afar, up close, and with
squinted eyes. buk does the same: **no flash is shown to the person without at least one round of
critique**. The person sees the result, not the critique (unless they ask for it).

## The loop (2 to 3 rounds, no more)

1. `python3 scripts/buk_render.py flash.svg` → `preview.png`, `thumbnail.png`, `values.png`,
   `plate.png`.
2. **Look at all four images** (image reading tool) and answer the questions below, for yourself.
3. Note the 1 to 3 most serious defects — no more: fix the most important first.
4. Edit the SVG (or the parameters of the pieces in `assets/components/`), revalidate, re-render.
5. Stop when no level 1 or 2 defect remains, or after 3 rounds (then say what could still be
   improved).

## The questions, by severity

**Level 1 — Readability (`thumbnail.png`)**
- At 2 cm, can you recognize the subject without hesitation? If not: rework the silhouette, not
  the details.
- Is the outer outline one continuous piece, thicker than everything else?
- Does it look like something else (pot, strawberry, blot)? If so, say what, and why.

**Level 2 — Values (`values.png`)**
- Three clear values: solid black, shaded, light. No grey mush.
- The black forms at least one mass that balances the drawing (not all on one side).
- The light (skin, highlights) is where the eye should go first.

**Level 3 — Construction (`plate.png`)**
- Step 1: does the silhouette hold up on its own? Step 2: does each inner line describe a form
  (fold, petal, feather) or is it decorative? Remove the decorative ones.
- Step 3: each shadow starts from a line, on one side only. A shadow on both sides of a line
  flattens the form.
- Compare with the motif sheet (`references/motifs/`): is the grammar respected?

**Level 4 — Finish (`preview.png`)**
- Nothing under 2 mm, no gap < 1.5 mm between parallel lines.
- Negative spaces (veins, feathers, reflections) are readable, not scratches.
- White highlights: 2 to 6, small, on the same side (a single light source, top left by
  convention).

## Critique vocabulary

Naming the defect precisely helps fix it: *soft silhouette*, *fading outline*, *floating shadow*
(touches no line), *double shadow* (on both sides of a line), *orphan black* (small isolated black
spot), *decorative line*, *clogged area* (too many lines close together), *unreadable negative
space*, *scattered light* (highlights on several sides), *dead centered composition* (everything
symmetrical for no reason).

## Keeping track

After a drawing session, if the person corrected something the critique should have caught, add
the lesson to the person's preferences (SKILL.md, "Where files go") or to the motif sheet (general
rule). That's how buk's taste gets refined.
