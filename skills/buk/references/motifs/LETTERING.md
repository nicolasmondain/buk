# Old school lettering

Piece: `lettering(f, text, cx, cy, height, ang=0, arc=0)` and `text_banner(f, text, cx, cy,
width)` in `assets/components/buk_classics.py`. Alphabet: A–Z, 0–9, `& ! ' - .`
(sheet: `dist/motifs/lettering.svg`, from `make buk-motifs`).

## Rules

- **Block capitals only**, wide, no thin serifs: it's sign painters' lettering, the kind that still
  reads in 30 years. No thin cursive, no lowercase.
- **Cap height ≥ 7 mm** → body in RL14 (1.7 mm). Below that, the piece switches to RL7
  (card index, small dates): keep it for secondary elements.
- **Generous spacing**: ink spreads over the years; tight letters fuse together. buk's alphabet
  leaves 2/3 of advance between letters — don't tighten it.
- **Short text**: 1 to 3 words (MOM, TRUE LOVE, HOLD FAST, LUCKY, a first name, a date).
- On a banner, the text follows the curve (`arc`) and leaves a margin at each end;
  `text_banner` computes the size and refuses to go below a 13.5 mm tall banner.

## Drop shadow

The classic style puts an offset black shadow at the bottom right. On **black** letters, a black
shadow merges into the letter, and an offset hairline makes the text look "bled" (tried and
dropped in buk's v1). The drop shadow requires **light-bodied** letters (black outline, skin or red
inside): to be developed. Meanwhile, buk lettering is solid black, without shadow.

## Typical mistakes

Letters too small or too thin · text too long for the banner · letters touching the edges of the
band · shadow doubling the line · mixing lettering styles.
