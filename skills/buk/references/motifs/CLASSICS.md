# Classics: the grammar of each motif

Pieces in `assets/components/buk_classics.py`; sheets in `flashes/_motifs/`
(`classics`, `heart_dagger`, `compositions`). Each piece: `piece(f, cx, cy, size, ang=…)`.

## Horseshoe — `horseshoe(f, cx, cy, h)`
- **Opening upwards** (it holds the luck); downwards, it pours it out: only flip it if the person
  asks.
- Thick band (≈ 40% of the radius), **heels** cut clean, **6 nail holes** in black on the groove,
  3 on each side.
- Band in skin, whip on the right half from the outer edge, white reflection on the left.
- Defect seen in v1: band too thin and pointed heels → looked like a magnet.

## Dice — `die(f, cx, cy, edge, faces=(top, left, right))`
- 3/4 view from above, **three visible faces**. Top in skin, left face in skin with whip,
  **right face in solid black with white pips**: this contrast is what makes a die read.
- In pairs, slightly different sizes and angles, different values (often 7 or 11 in total).

## Cards — `card(f, cx, cy, h, value, suit)` · `suit(f, kind, cx, cy, s)`
- Ratio 0.7, rounded corners, **index** (letter + small suit) top left and upside down bottom
  right, large suit in the center (≈ 30% of the height).
- Suits: hearts and diamonds in **red**, spades and clubs in **black**.
- Drop shadow of the card on the skin (right and bottom) for volume.
- **Don't overlap two cards**: their inside is skin, the one behind would show through. Lay them
  out in a fan, side by side.

## Anchor — `anchor(f, cx, cy, h)`
- Ring at the top, **stock** (crossbar) in solid black with balls and reflection, shank and arms
  in **a single outline**, **spade-shaped flukes** extending the arms.
- Whip from left to right on the shank and arms.
- With a banner: run it **over the shank, under the stock**, never over the arms (they're what make
  the anchor recognizable). Classic: HOLD FAST.
- Defect seen in v1: flukes like bulging arrows, set crooked.

## Skull — `skull(f, cx, cy, h)`
- Front view: wide cranium, marked cheekbones, narrow jaw.
- **Eye sockets and nose (inverted heart) in solid black**, white reflection in each socket.
- Teeth: one band, a bite line, 5 separations.
- Whip at the temples, under the cheekbones and under the jaw; skin makes the white of the bone.

## Heart — `heart(f, cx, cy, width)`
- Solid red, **black crescent along the lower left edge** extended by a whip, white comma at the
  top right.
- With a dagger: the **guard above the heart**, the blade going through it.
- With a banner (MOM): banner in front, over the lower third of the heart.

## Dagger — `dagger(f, cx, cy, length, ang)`
- Pommel and guard in solid black, handle with rings, blade with a central ridge and whip on one
  half. It emphasizes the axis of the limb: place it along the axis of the forearm or shin.

## Composing with a banner in front

`text_banner(..., in_front=True)` (the default) **cuts out** everything already drawn under the
band and the tails (`Flash.mask`). Call order: first what is behind, then the banner. The same
`f.mask(x1, y1, x2, y2)` works for any rectangular element placed in front.

## Next

Panther, snake, flames, web, ship, lighthouse, pin-up: see `BESTIARY.md`.
Still to do: moon, crawling panther, tiger, wolf, owl, gypsy, hand and dagger.
