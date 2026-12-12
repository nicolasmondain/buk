"""Old school classics: block lettering, text banner, horseshoe, dice, cards,
nautical anchor, heart, dagger, skull.

Same conventions as buk_components: each piece is placed by a center, a size and an
angle, and puts its paths in the standard layers of a `Flash`.
Sheets: references/motifs/LETTERING.md and references/motifs/CLASSICS.md.
"""
from __future__ import annotations

import math
import re

from buk_components import Flash, P, rot

# --------------------------------------------------------------------------- lettering

# Skeletons of "block" capitals on a 4 x 6 grid (y pointing down). Drawn with the RL14
# (thick line = letter body) with an optional drop shadow offset to the bottom right.
GLYPHS = {
    "A": "M0 6 L2 0 L4 6 M0.75 3.9 L3.25 3.9",
    "B": "M0 6 L0 0 L2.5 0 C3.9 0 3.9 3 2.5 3 L0 3 M2.5 3 C4.2 3 4.2 6 2.5 6 L0 6",
    "C": "M4 1.1 C3.3 -0.3 0 -0.3 0 3 C0 6.3 3.3 6.3 4 4.9",
    "D": "M0 0 L0 6 L1.7 6 C4.3 6 4.3 0 1.7 0 L0 0",
    "E": "M4 0 L0 0 L0 6 L4 6 M0 3 L3 3",
    "F": "M4 0 L0 0 L0 6 M0 3 L3 3",
    "G": "M4 1.1 C3.3 -0.3 0 -0.3 0 3 C0 6.3 4 6.4 4 3.6 L2.3 3.6",
    "H": "M0 0 L0 6 M4 0 L4 6 M0 3 L4 3",
    "I": "M2 0 L2 6 M0.8 0 L3.2 0 M0.8 6 L3.2 6",
    "J": "M4 0 L4 4.2 C4 6.5 0.3 6.5 0 4.5",
    "K": "M0 0 L0 6 M4 0 L0 3.6 M1.5 2.6 L4 6",
    "L": "M0 0 L0 6 L4 6",
    "M": "M0 6 L0 0 L2 3.4 L4 0 L4 6",
    "N": "M0 6 L0 0 L4 6 L4 0",
    "O": "M2 0 C-0.6 0 -0.6 6 2 6 C4.6 6 4.6 0 2 0 Z",
    "P": "M0 6 L0 0 L2.5 0 C4.2 0 4.2 3.4 2.5 3.4 L0 3.4",
    "Q": "M2 0 C-0.6 0 -0.6 6 2 6 C4.6 6 4.6 0 2 0 Z M2.5 4.3 L4.2 6.3",
    "R": "M0 6 L0 0 L2.5 0 C4.2 0 4.2 3.4 2.5 3.4 L0 3.4 M2.1 3.4 L4 6",
    "S": "M3.9 1 C3.3 -0.3 0.2 -0.3 0.2 1.6 C0.2 3.3 3.9 2.6 3.9 4.4 C3.9 6.4 0.6 6.4 0 5",
    "T": "M0 0 L4 0 M2 0 L2 6",
    "U": "M0 0 L0 4 C0 6.6 4 6.6 4 4 L4 0",
    "V": "M0 0 L2 6 L4 0",
    "W": "M0 0 L1 6 L2 2.4 L3 6 L4 0",
    "X": "M0 0 L4 6 M4 0 L0 6",
    "Y": "M0 0 L2 3 L4 0 M2 3 L2 6",
    "Z": "M0 0 L4 0 L0 6 L4 6",
    "0": "M2 0 C0 0 0 6 2 6 C4 6 4 0 2 0 Z",
    "1": "M0.9 1.2 L2.4 0 L2.4 6 M0.9 6 L3.9 6",
    "2": "M0.2 1.3 C0.8 -0.4 3.9 -0.4 3.8 1.8 C3.7 3.4 0.4 4.6 0 6 L4 6",
    "3": "M0.2 0.9 C1 -0.4 4 -0.3 3.8 1.6 C3.7 2.7 2.5 3 1.6 3 C2.7 3 4 3.3 4 4.6 C4 6.4 0.8 6.4 0 5.2",
    "4": "M3 6 L3 0 L0 4.2 L4 4.2",
    "5": "M3.8 0 L0.6 0 L0.3 2.8 C2.2 1.9 4 2.6 4 4.3 C4 6.4 0.8 6.4 0 5.2",
    "6": "M3.6 0.6 C2.4 -0.4 0 0 0 3.4 C0 6.4 4 6.6 4 4.2 C4 2.2 1 2 0.1 3.6",
    "7": "M0 0 L4 0 L1.5 6",
    "8": "M2 3 C-0.1 3 0 0 2 0 C4 0 4.1 3 2 3 C-0.3 3 -0.3 6 2 6 C4.3 6 4.3 3 2 3 Z",
    "9": "M3.9 2.6 C3 4 0 3.8 0 1.9 C0 -0.5 4 -0.6 4 2.4 C4 5.8 1.6 6.4 0.4 5.4",
    "&": "M4 6 L1 1.8 C0.3 0.6 1 0 1.8 0 C2.6 0 3.2 0.7 2.6 1.7 L0.4 4 C-0.4 5.2 0.4 6.2 1.6 6.1 C2.6 6 3.4 5 3.8 3.8",
    "!": "M2 0 L2 4 M2 5.8 L2 6",
    "'": "M2 0 L1.6 1.6",
    "-": "M0.8 3.4 L3.2 3.4",
    ".": "M2 5.8 L2 6",
}
ADVANCE, SPACING = 4.0, 2.6  # glyph width and letter spacing, in grid units


def _glyph_points(cmds: str):
    """Split a glyph into point subpaths (curves kept as commands)."""
    toks = re.findall(r"[MLCZ]|-?\d*\.?\d+", cmds)
    out, i, cmd = [], 0, None
    while i < len(toks):
        if toks[i] in "MLCZ":
            cmd = toks[i]; i += 1
            if cmd == "Z":
                out.append(("Z", ())); continue
        n = {"M": 2, "L": 2, "C": 6}[cmd]
        out.append((cmd, tuple(float(v) for v in toks[i:i + n]))); i += n
    return out


def text_width(text: str, height: float) -> float:
    s = height / 6
    n = len(text)
    return (n * ADVANCE + max(0, n - 1) * SPACING - sum(ADVANCE - 1.2 for c in text if c == " ")) * s


def lettering(f: Flash, text: str, cx, cy, height, ang=0.0, arc=0.0, shadow=False):
    """Block capitals centered on (cx, cy), cap height `height` mm.

    `arc` > 0 bends the line upwards (rise in mm at the center), to follow a banner.
    Height >= 7 mm: body with the RL14 (option `shadow=True`: offset RL9 shadow line; in tests it
    makes the text "bleed", so it is off by default). Below that (card index...): RL7 only.
    """
    text = text.upper()
    s = height / 6
    total = text_width(text, height)
    x = -total / 2
    strong = height >= 7
    off = s * .78  # drop shadow offset: a detached line, separated from the letter by skin
    for c in text:
        if c == " ":
            x += 1.2 * s + SPACING * s
            continue
        g = GLYPHS.get(c)
        if g is None:
            x += ADVANCE * s + SPACING * s
            continue

        def tp(gx, gy, dx=0.0, dy=0.0):
            lx = x + gx * s
            ly = -height / 2 + gy * s - (arc * (1 - (2 * lx / total) ** 2) if total else 0)
            X, Y = rot(lx + dx, ly + dy, ang)
            return f"{cx + X:.2f} {cy + Y:.2f}"

        for layer, dx, dy in ((("letter-shadow", off, off),) if (shadow and strong) else ()) + \
                ((("letter" if strong else "inner"), 0.0, 0.0),):
            d = []
            for cmd, v in _glyph_points(g):
                if cmd == "Z":
                    d.append("Z")
                elif cmd == "C":
                    d.append("C" + " ".join(tp(v[k], v[k + 1], dx, dy) for k in (0, 2, 4)))
                else:
                    d.append(cmd + tp(v[0], v[1], dx, dy))
            f.add(layer, " ".join(d))
        x += ADVANCE * s + SPACING * s


def text_banner(f: Flash, text: str, cx, cy, width, height=None, fold=None, in_front=True):
    """Horizontal banner centered on (cx, cy) with its text (size fitted).

    `in_front=True`: the banner passes in front of what is already drawn (cut out underneath).
    """
    from buk_components import banner
    h = height or max(13.5, width * .16)
    fold = fold or h * .65
    if in_front:
        x1, x2, top, bot = cx - width / 2, cx + width / 2, cy - h / 2, cy + h / 2
        f.mask(x1 + fold, top - 1.6, x2 - fold, bot)
        f.mask(x1, top + h * .35, x1 + fold, bot + h * .35)
        f.mask(x2 - fold, top + h * .35, x2, bot + h * .35)
    banner(f, cx - width / 2, cx + width / 2, cy, h, fold=fold)
    usable = width - 2 * fold - 2 * h * .45
    ht = min(h * .54, 6 * usable / max(1e-6, text_width(text, 6)))
    lettering(f, text, cx, cy - 1.0, ht, arc=1.4)


# --------------------------------------------------------------------------- heart and dagger

def heart(f: Flash, cx, cy, width, ang=0.0, shade=True):
    """Traditional heart, width `width` mm: red, black crescent + bottom-left whip, white comma."""
    w = width

    def p():
        return P(cx, cy, w / 50, ang)
    outline = (p().M(0, 21).C(-13, 11, -25, 3, -25, -8).C(-25, -16, -19, -21, -12, -21)
               .C(-6, -21, -2, -17, 0, -13).C(2, -17, 6, -21, 12, -21)
               .C(19, -21, 25, -16, 25, -8).C(25, 3, 13, 11, 0, 21).Z())
    f.add("red", outline).add("outline", outline)
    if shade:
        f.add("black-fine", p().M(0, 21).C(-13, 11, -25, 3, -25, -8).C(-25, -12, -23.5, -15.5, -21, -17.5)
              .C(-22.4, -11, -20.5, -3, -14, 3.5).C(-9, 8.5, -4, 13.5, 0, 17.3).Z())
        f.add("shading", p().M(0, 17.3).C(-4, 13.5, -9, 8.5, -14, 3.5).C(-20.5, -3, -22.4, -11, -21, -17.5)
              .C(-19, -19, -17, -19.6, -15.5, -19.6).C(-16.5, -12, -14, -4.5, -8, 1.5)
              .C(-4.5, 5, -1.5, 8.5, 0, 11).Z(), direction=-45 + ang)
    f.add("highlights", p().M(14, -17).C(17.5, -17, 20.5, -14.4, 21, -10.4).C(19.2, -12.6, 16.6, -14.4, 14, -15)
          .C(13.1, -15.3, 13.1, -16.8, 14, -17).Z())


def dagger(f: Flash, cx, cy, length, ang=0.0):
    """Vertical dagger (point down at ang=0), total length `length` mm, centered in the middle.

    Pommel and guard in solid black, blade with a central ridge and whip on the left half,
    white highlight on the pommel.
    """
    L = length

    def p():
        return P(cx, cy, L / 100, ang)
    pommel = p().M(0, -50).C(3.5, -50, 4.6, -47, 4.6, -45.5).C(4.6, -43, 2.5, -41.5, 0, -41.5) \
        .C(-2.5, -41.5, -4.6, -43, -4.6, -45.5).C(-4.6, -47, -3.5, -50, 0, -50).Z()
    grip = p().M(-2.6, -41.5).L(-3.2, -24).L(3.2, -24).L(2.6, -41.5).Z()
    guard = (p().M(-17, -24).C(-19.5, -24, -21, -22.5, -21, -21).C(-21, -19.5, -19.5, -18, -17, -18)
             .L(17, -18).C(19.5, -18, 21, -19.5, 21, -21).C(21, -22.5, 19.5, -24, 17, -24).Z())
    blade = p().M(-5, -18).L(-5, 32).L(0, 50).L(5, 32).L(5, -18).Z()
    f.add("black", pommel).add("black", guard).add("black-fine", grip)
    for z in (blade, guard, grip, pommel):
        f.add("outline", z)
    f.add("inner", p().M(0, -18).L(0, 46))
    f.add("shading", p().M(-5, -18).L(0, -18).L(0, 50).L(-5, 32).Z(), direction=0 + ang)
    for y in (-37, -32.5, -28):  # grip rings reserved in skin
        f.add("black-fine", p().M(-2.9, y).L(2.9, y).L(2.9, y + 1.2).L(-2.9, y + 1.2).Z())
    f.add("highlights", p().M(-1.8, -47.6).C(-1.2, -48.6, .4, -48.8, 1.2, -48.2).C(.2, -47.9, -.8, -47.4, -1.4, -46.6)
          .C(-1.9, -46.6, -2.1, -47.1, -1.8, -47.6).Z())


# --------------------------------------------------------------------------- horseshoe

def horseshoe(f: Flash, cx, cy, h, ang=0.0):
    """Horseshoe opening upwards (lucky charm), height `h` mm.

    Bare-skin band with whip on the right half, 6 nail holes in black, widened heels
    (ends), white highlight on the left.
    """
    def pt(r_x, r_y, t):
        return r_x * math.cos(math.radians(t)), .08 + r_y * math.sin(math.radians(t))

    def p():
        return P(cx, cy, h / 2.2, ang)

    t0, t1 = -52, 232
    ri_x, ri_y = .52, .6
    ts = [t0 + (t1 - t0) * i / 40 for i in range(41)]
    pp = p()
    pp.M(*pt(1, 1.08, ts[0]))
    for t in ts[1:]:
        pp.L(*pt(1, 1.08, t))
    for t in reversed(ts):
        pp.L(*pt(ri_x, ri_y, t))
    pp.Z()
    band = str(pp)
    f.add("outline", band)
    # Shadow: right half, from the outer edge.
    sh = p()
    tsr = [t0 + (100 - t0) * i / 20 for i in range(21)]
    sh.M(*pt(1, 1.08, tsr[0]))
    for t in tsr[1:]:
        sh.L(*pt(1, 1.08, t))
    for t in reversed(tsr):
        sh.L(*pt(.8, .87, t))
    f.add("shading", sh.Z(), direction=-135 + ang)
    # Center line (groove) and nail holes.
    groove = p()
    groove.M(*pt(.76, .84, t0 + 10))
    for i in range(1, 31):
        groove.L(*pt(.76, .84, t0 + 10 + (t1 - t0 - 20) * i / 30))
    f.add("details", groove)
    for t in (-25, 10, 45, 135, 170, 205):
        x, y = pt(.76, .84, t)
        f.add("black-fine", P(cx, cy, h / 2.2, ang).M(x - .06, y - .065).L(x + .06, y - .065)
              .L(x + .06, y + .065).L(x - .06, y + .065).Z())
    f.add("highlights", p().M(*pt(.93, 1.0, 150)).C(*pt(.96, 1.03, 165), *pt(.96, 1.03, 185), *pt(.93, 1.0, 200))
          .L(*pt(.89, .96, 195)).C(*pt(.91, .98, 182), *pt(.91, .98, 168), *pt(.89, .96, 155)).Z())


# --------------------------------------------------------------------------- dice

PIPS = {1: [(.5, .5)], 2: [(.27, .27), (.73, .73)], 3: [(.25, .25), (.5, .5), (.75, .75)],
        4: [(.27, .27), (.73, .27), (.27, .73), (.73, .73)],
        5: [(.25, .25), (.75, .25), (.5, .5), (.25, .75), (.75, .75)],
        6: [(.27, .2), (.27, .5), (.27, .8), (.73, .2), (.73, .5), (.73, .8)]}


def die(f: Flash, cx, cy, edge, faces=(5, 3, 6), ang=0.0):
    """Die in perspective (3 faces: top, left, right), edge `edge` mm.

    Top in bare skin, left face in bare skin with whip, right face in solid black with white pips:
    the contrast that makes a die readable from a distance.
    """
    a = edge
    k = .87

    def q(x, y):
        X, Y = rot(x * a, y * a, ang)
        return cx + X, cy + Y

    def poly(pts):
        return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in (q(*p) for p in pts)) + " Z"

    top = [(0, -1), (k, -.5), (0, 0), (-k, -.5)]
    left = [(-k, -.5), (0, 0), (0, 1), (-k, .5)]
    right = [(0, 0), (k, -.5), (k, .5), (0, 1)]
    f.add("black", poly(right))
    f.add("shading", poly([(-k, .1), (0, .6), (0, 1), (-k, .5)]), direction=-90 + ang)
    f.add("outline", poly([(0, -1), (k, -.5), (k, .5), (0, 1), (-k, .5), (-k, -.5)]))
    f.add("inner", poly(top))
    f.add("inner", "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in (q(0, 0), q(0, 1))))
    faces_def = [  # origin, U, V
        ((0, -1), (k, .5), (-k, .5), faces[0], "black-fine"),
        ((-k, -.5), (k, .5), (0, 1), faces[1], "black-fine"),
        ((0, 0), (k, -.5), (0, 1), faces[2], "highlights"),
    ]
    for (ox, oy), (ux, uy), (vx, vy), n, layer in faces_def:
        for u, v in PIPS[n]:
            x, y = ox + u * ux + v * vx, oy + u * uy + v * vy
            r = .085
            f.add(layer, P(*q(x, y), a, ang).M(-r, 0).C(-r, -r * .55, r, -r * .55, r, 0)
                  .C(r, r * .55, -r, r * .55, -r, 0).Z())


# --------------------------------------------------------------------------- cards

def suit(f: Flash, kind: str, cx, cy, s, ang=0.0, layer=None):
    """Card suit symbol: hearts, diamonds (red), spades, clubs (black). `s` = half-height mm."""
    p = P(cx, cy, s, ang)
    if kind == "hearts":
        p.M(0, 1).C(-.55, .5, -1, .15, -1, -.3).C(-1, -.7, -.7, -.95, -.45, -.95).C(-.2, -.95, -.05, -.8, 0, -.6) \
            .C(.05, -.8, .2, -.95, .45, -.95).C(.7, -.95, 1, -.7, 1, -.3).C(1, .15, .55, .5, 0, 1).Z()
    elif kind == "diamonds":
        p.M(0, -1).C(.25, -.6, .45, -.3, .72, 0).C(.45, .3, .25, .6, 0, 1).C(-.25, .6, -.45, .3, -.72, 0) \
            .C(-.45, -.3, -.25, -.6, 0, -1).Z()
    elif kind == "spades":
        p.M(0, -1).C(.3, -.55, 1, -.25, 1, .22).C(1, .62, .5, .78, .12, .45).L(.32, 1).L(-.32, 1).L(-.12, .45) \
            .C(-.5, .78, -1, .62, -1, .22).C(-1, -.25, -.3, -.55, 0, -1).Z()
    else:  # clubs
        p.M(0, -1).C(.45, -1, .55, -.45, .3, -.22).C(.7, -.5, 1.1, -.1, .9, .25).C(.75, .55, .35, .5, .15, .3) \
            .L(.3, 1).L(-.3, 1).L(-.15, .3).C(-.35, .5, -.75, .55, -.9, .25).C(-1.1, -.1, -.7, -.5, -.3, -.22) \
            .C(-.55, -.45, -.45, -1, 0, -1).Z()
    red = kind in ("hearts", "diamonds")
    f.add(layer or ("red" if red else "black-fine"), p)
    f.add("details" if s < 4 else "outline", p)


_suit = suit  # alias: `card` takes a `suit` argument that shadows the function


def card(f: Flash, cx, cy, h, value="A", suit="spades", ang=0.0):
    """Playing card (h = height mm, ratio 0.7): bare-skin background, corner index + large suit."""
    w = h * .7
    r = h * .06

    def q(x, y):
        X, Y = rot(x, y, ang)
        return f"{cx + X:.2f} {cy + Y:.2f}"
    hw, hh = w / 2, h / 2
    d = (f"M{q(-hw + r, -hh)} L{q(hw - r, -hh)} Q{q(hw, -hh)} {q(hw, -hh + r)} L{q(hw, hh - r)} "
         f"Q{q(hw, hh)} {q(hw - r, hh)} L{q(-hw + r, hh)} Q{q(-hw, hh)} {q(-hw, hh - r)} "
         f"L{q(-hw, -hh + r)} Q{q(-hw, -hh)} {q(-hw + r, -hh)} Z")
    f.add("outline", d)
    # Drop shadow of the card on the skin (right and bottom): gives volume.
    f.add("shading", (f"M{q(hw, -hh + r * 2)} L{q(hw + h * .05, -hh + r * 2 + h * .04)} "
                      f"L{q(hw + h * .05, hh + h * .04)} L{q(-hw + r * 2, hh + h * .04)} L{q(-hw + r * 2, hh)} "
                      f"L{q(hw - r, hh)} Q{q(hw, hh)} {q(hw, hh - r)} Z"), direction=180 + ang)
    big = h * .15
    X, Y = rot(0, h * .02, ang)
    _suit(f, suit, cx + X, cy + Y, big, ang)
    ih = max(4.5, h * .1)
    for sx, sy, a2 in ((-1, -1, 0), (1, 1, 180)):
        X, Y = rot(sx * (hw - ih * .55), sy * (hh - ih * .75), ang)
        lettering(f, value, cx + X, cy + Y, ih, ang=ang + a2, shadow=False)
        X, Y = rot(sx * (hw - ih * .55), sy * (hh - ih * 1.95), ang)
        _suit(f, suit, cx + X, cy + Y, ih * .38, ang + a2)


# --------------------------------------------------------------------------- anchor

def anchor(f: Flash, cx, cy, h, ang=0.0):
    """Nautical anchor, height `h` mm: ring, black stock (bar), shank and arms in one piece
    shaded with whip, flukes (arrowheads) in solid black."""
    def p():
        return P(cx, cy, h / 2, ang)
    w = .065
    R1, R2, oy = .8, .66, .05

    def arc(r, t):
        return r * math.cos(math.radians(t)), oy + r * math.sin(math.radians(t))
    tin = math.degrees(math.acos(w / R2))  # angle where the inner circle crosses the shank
    a0, a1 = 28, 152
    b = p().M(-w, -.66).L(-w, oy + math.sqrt(R2 ** 2 - w ** 2))
    for i in range(1, 13):
        b.L(*arc(R2, (180 - tin) + (a1 - (180 - tin)) * i / 12))
    for i in range(0, 25):
        b.L(*arc(R1, a1 - (a1 - a0) * i / 24))
    for i in range(0, 13):
        b.L(*arc(R2, a0 + (tin - a0) * i / 12))
    b.L(w, -.66).Z()
    f.add("shading", b, direction=0 + ang)
    f.add("outline", b)
    f.add("inner", p().M(0, -.62).L(0, .78))
    # Flukes: spearheads continuing each arm.
    for t, sgn in ((a0, 1), (a1, -1)):
        xm, ym = arc((R1 + R2) / 2, t)
        tr = math.radians(t)
        tx, ty = (math.sin(tr), -math.cos(tr)) if sgn > 0 else (-math.sin(tr), math.cos(tr))
        if ty > 0:
            tx, ty = -tx, -ty
        nx, ny = -ty, tx
        L1, W1 = .24, .085
        base = (xm - tx * .04, ym - ty * .04)
        apex = (xm + tx * L1, ym + ty * L1)
        fluke = (p().M(base[0] + nx * .05, base[1] + ny * .05)
                 .L(base[0] + nx * W1 * 1.5 + tx * .03, base[1] + ny * W1 * 1.5 + ty * .03).L(*apex)
                 .L(base[0] - nx * W1 * 1.5 + tx * .03, base[1] - ny * W1 * 1.5 + ty * .03)
                 .L(base[0] - nx * .05, base[1] - ny * .05).Z())
        f.add("black", fluke).add("outline", fluke)
    # Stock: horizontal bar in solid black with balls, in front of the shank.
    stock = (p().M(-.44, -.76).L(.44, -.76).C(.5, -.76, .52, -.7, .52, -.705).C(.52, -.66, .5, -.66, .44, -.66)
           .L(-.44, -.66).C(-.5, -.66, -.52, -.66, -.52, -.705).C(-.52, -.7, -.5, -.76, -.44, -.76).Z())
    f.add("black", stock).add("outline", stock)
    for sgn in (-1, 1):
        ball = p().M(sgn * .5, -.775).C(sgn * .58, -.775, sgn * .6, -.71, sgn * .6, -.71) \
            .C(sgn * .6, -.65, sgn * .56, -.635, sgn * .5, -.635).C(sgn * .44, -.635, sgn * .42, -.67, sgn * .42, -.705) \
            .C(sgn * .42, -.74, sgn * .44, -.775, sgn * .5, -.775).Z()
        f.add("black", ball).add("outline", ball)
    head = p().M(-w, -.88).L(w, -.88).L(w, -.76).L(-w, -.76).Z()
    f.add("black", head).add("outline", head)
    ring = p().M(0, -1).C(.09, -1, .11, -.95, .11, -.94).C(.11, -.9, .08, -.88, 0, -.88) \
        .C(-.08, -.88, -.11, -.9, -.11, -.94).C(-.11, -.95, -.09, -1, 0, -1).Z()
    f.add("outline", ring)
    f.add("highlights", p().M(-.38, -.735).L(-.1, -.735).L(-.1, -.718).L(-.38, -.718).Z())


# --------------------------------------------------------------------------- skull

def skull(f: Flash, cx, cy, h, ang=0.0):
    """Skull from the front, height `h` mm: eye sockets and nose in solid black, teeth,
    cheekbones, whip at the temples and under the cheekbones. The skin is the white of the bone."""
    def p():
        return P(cx, cy, h / 1.72, ang)
    head = (p().M(0, -1).C(.56, -1, .82, -.6, .8, -.2).C(.79, .06, .7, .2, .6, .28).L(.52, .44)
            .C(.5, .62, .32, .72, 0, .72).C(-.32, .72, -.5, .62, -.52, .44).L(-.6, .28)
            .C(-.7, .2, -.79, .06, -.8, -.2).C(-.82, -.6, -.56, -1, 0, -1).Z())
    f.add("outline", head)
    for sgn in (-1, 1):
        socket = (p().M(sgn * .08, -.12).C(sgn * .1, -.3, sgn * .3, -.34, sgn * .45, -.26)
                  .C(sgn * .58, -.18, sgn * .56, .04, sgn * .4, .1).C(sgn * .26, .15, sgn * .07, .08, sgn * .08, -.12).Z())
        f.add("black", socket).add("outline", socket)
        f.add("shading", p().M(sgn * .8, -.2).C(sgn * .82, -.6, sgn * .56, -1, 0, -1)
              .C(sgn * .45, -.88, sgn * .64, -.55, sgn * .62, -.2).Z(), direction=(0 if sgn > 0 else 180) + 180 + ang)
        f.add("inner", p().M(sgn * .6, .24).C(sgn * .5, .2, sgn * .4, .24, sgn * .3, .34))
        f.add("shading", p().M(sgn * .6, .26).C(sgn * .5, .22, sgn * .4, .26, sgn * .3, .36)
              .C(sgn * .42, .36, sgn * .5, .36, sgn * .53, .42).Z(), direction=90 + ang)
        f.add("highlights", p().M(sgn * .3, -.2).C(sgn * .36, -.24, sgn * .43, -.22, sgn * .46, -.17)
              .C(sgn * .4, -.19, sgn * .35, -.19, sgn * .3, -.16).Z())
    nose = p().M(0, .12).C(.03, .17, .12, .26, .07, .32).C(.04, .34, .02, .31, 0, .28) \
        .C(-.02, .31, -.04, .34, -.07, .32).C(-.12, .26, -.03, .17, 0, .12).Z()
    f.add("black", nose).add("outline", nose)
    # Teeth: band, bite line and separations.
    f.add("inner", p().M(-.34, .42).C(-.2, .46, .2, .46, .34, .42))
    f.add("inner", p().M(-.33, .54).C(-.2, .57, .2, .57, .33, .54))
    for x in (-.24, -.12, 0, .12, .24):
        f.add("details", p().M(x, .44 + abs(x) * -.05).L(x, .66 - abs(x) * .25))
    f.add("shading", p().M(-.52, .44).C(-.5, .62, -.32, .72, 0, .72).C(.32, .72, .5, .62, .52, .44)
          .C(.42, .56, .3, .64, 0, .65).C(-.3, .64, -.42, .56, -.52, .44).Z(), direction=-90 + ang)
