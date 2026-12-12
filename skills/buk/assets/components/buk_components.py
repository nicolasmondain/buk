"""Library of old school pieces to build flashes following the buk contract.

Each piece returns SVG paths in absolute coordinates (mm). Pieces know nothing about
layers: the `Flash` puts each path in the right layer (technique, needle, ink, order).
Every function takes a center, a size and an angle, so that a rose, a leaf or a banner
can be recomposed at any scale.

Minimal usage:
    from buk_components import Flash, rose, leaf
    f = Flash("Rose", 60, 60, placement="calf")
    rose(f, 30, 28, 18)
    leaf(f, 14, 44, 14, angle=200)
    f.write("rose.svg")
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from buk_lib import inside, path_subpaths  # noqa: E402

BLACK, RED, WHITE = "#111111", "#C1121F", "#FFFFFF"

# Standard layers of a buk flash: id -> (kind, technique, needle, ink, order, stacking)
LAYERS = {
    "shading":       ("zone", "whip",            "RM9",  "black", 3, 2),
    "red":           ("zone", "solid-red",       "RM11", "red",   5, 1),
    "black":         ("zone", "solid-black",     "RM13", "black", 4, 3),
    "black-fine":    ("zone", "solid-black",     "RS9",  "black", 4, 3),
    "highlights":    ("zone", "highlight-white", "RL5",  "white", 6, 4),
    "outline":       ("line", "bold-line",       "RL11", "black", 1, 6),
    "inner":         ("line", "lining",          "RL7",  "black", 2, 5),
    "details":       ("line", "lining",          "RL5",  "black", 2, 5),
    "letter-shadow": ("line", "lining",          "RL9",  "black", 2, 5.5),
    "letter":        ("line", "bold-line",       "RL14", "black", 1, 7),
}
STROKE = {"outline": 1.4, "inner": 1.0, "details": 0.8, "letter": 1.7, "letter-shadow": 1.2}
FILL = {"shading": BLACK, "red": RED, "black": BLACK, "black-fine": BLACK, "highlights": WHITE}


# --------------------------------------------------------------------------- geometry

def rot(x, y, ang, cx=0.0, cy=0.0):
    a = math.radians(ang)
    return (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))


class P:
    """Path builder in a local frame (unit = `s` mm), rotated by `ang` around (cx, cy)."""

    def __init__(self, cx, cy, s=1.0, ang=0.0, flip=False):
        self.cx, self.cy, self.s, self.ang, self.flip = cx, cy, s, ang, flip
        self.d = []

    def _p(self, x, y):
        if self.flip:
            x = -x
        X, Y = rot(x * self.s, y * self.s, self.ang)
        return f"{self.cx + X:.2f} {self.cy + Y:.2f}"

    def M(self, x, y):
        self.d.append("M" + self._p(x, y)); return self

    def L(self, x, y):
        self.d.append("L" + self._p(x, y)); return self

    def C(self, x1, y1, x2, y2, x, y):
        self.d.append("C" + " ".join((self._p(x1, y1), self._p(x2, y2), self._p(x, y)))); return self

    def Q(self, x1, y1, x, y):
        self.d.append("Q" + " ".join((self._p(x1, y1), self._p(x, y)))); return self

    def Z(self):
        self.d.append("Z"); return self

    def __str__(self):
        return " ".join(self.d)


# --------------------------------------------------------------------------- flash

def reserve(pt, x0, y0, x1, y1, x2, y2, x3, y3, w0=.012, w1=.004):
    """Tapered band of skin along a Bezier curve (local frame of a `P`).

    Appended to the path of a black zone: with fill-rule evenodd it becomes a skin reserve
    (feather separation, vein, reflection). Widths w0 -> w1 in local units.
    """
    pts = []
    for i in range(13):
        t = i / 12
        mt = 1 - t
        x = mt**3 * x0 + 3 * mt * mt * t * x1 + 3 * mt * t * t * x2 + t**3 * x3
        y = mt**3 * y0 + 3 * mt * mt * t * y1 + 3 * mt * t * t * y2 + t**3 * y3
        dx = 3 * mt * mt * (x1 - x0) + 6 * mt * t * (x2 - x1) + 3 * t * t * (x3 - x2)
        dy = 3 * mt * mt * (y1 - y0) + 6 * mt * t * (y2 - y1) + 3 * t * t * (y3 - y2)
        n = math.hypot(dx, dy) or 1
        pts.append((x, y, -dy / n, dx / n, w0 + (w1 - w0) * t))
    pt.M(pts[0][0] + pts[0][2] * pts[0][4], pts[0][1] + pts[0][3] * pts[0][4])
    for x, y, nx, ny, w in pts[1:]:
        pt.L(x + nx * w, y + ny * w)
    for x, y, nx, ny, w in reversed(pts):
        pt.L(x - nx * w, y - ny * w)
    return pt.Z()


class Flash:
    def __init__(self, title, width_mm, height_mm, placement=""):
        self.title, self.w, self.h, self.placement = title, width_mm, height_mm, placement
        self.layers = {k: [] for k in LAYERS}
        self.needles = {}
        self.directions = {}

    def add(self, layer, d, direction=None):
        """Add a path to a layer. `direction` (degrees) = whip direction for this zone."""
        self.layers[layer].append((str(d), direction))
        return self

    @classmethod
    def from_svg(cls, path):
        """Load an existing flash (imported or drawn) to rework it with the buk pieces.

        Each SVG layer goes into the matching standard layer; you can then `mask(...)` an
        area (old lettering), add `lettering(...)`, drops, etc.
        """
        import xml.etree.ElementTree as ET
        tech2layer = {"bold-line": "outline", "lining": "inner", "solid-red": "red", "solid-black": "black",
                       "whip": "shading", "pepper": "shading", "highlight-white": "highlights"}
        root = ET.parse(path).getroot()
        vb = [float(v) for v in root.get("viewBox").split()]
        f = cls(root.get("data-buk-title", Path(path).stem), vb[2], vb[3], root.get("data-buk-placement", ""))
        for g in root:
            tech = g.get("data-technique")
            if tech not in tech2layer:
                continue
            layer = tech2layer[tech]
            if layer == "inner" and g.get("data-needle") == "RL5":
                layer = "details"
            for el in g.iter():
                if el.tag.endswith("path") and el.get("d"):
                    dirv = el.get("data-direction")
                    f.add(layer, el.get("d"), float(dirv) if dirv else None)
        return f

    def mask(self, x1, y1, x2, y2):
        """Cut out everything already drawn inside the rectangle (x1, y1)-(x2, y2).

        Call it right before placing an element "in front" whose inside is bare skin
        (banner, card...): without it, the red and the lines behind would show through,
        on the preview as on the stencil.
        """
        regions = [  # 4 disjoint convex regions forming the outside of the rectangle
            [(0, 1, -y1)],                                   # y <= y1
            [(0, -1, y2)],                                   # y >= y2
            [(0, -1, y1), (0, 1, -y2), (1, 0, -x1)],          # y1<y<y2 and x <= x1
            [(0, -1, y1), (0, 1, -y2), (-1, 0, x2)],          # y1<y<y2 and x >= x2
        ]

        def clip(poly, a, b, c):
            out = []
            n = len(poly)
            for i in range(n):
                p1, p2 = poly[i], poly[(i + 1) % n]
                v1, v2 = a * p1[0] + b * p1[1] + c, a * p2[0] + b * p2[1] + c
                if v1 <= 0:
                    out.append(p1)
                if (v1 <= 0) != (v2 <= 0):
                    t = v1 / (v1 - v2)
                    out.append((p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1])))
            return out

        def is_in(x, y):
            return x1 < x < x2 and y1 < y < y2

        def fmtp(pts, close):
            return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + (" Z" if close else "")

        for cid, items in self.layers.items():
            kind = LAYERS[cid][0]
            new = []
            for d, direction in items:
                subs, closed = path_subpaths(d)
                pts = [q for sp in subs for q in sp]
                if not pts or (max(q[0] for q in pts) <= x1 or min(q[0] for q in pts) >= x2
                               or max(q[1] for q in pts) <= y1 or min(q[1] for q in pts) >= y2):
                    new.append((d, direction))  # does not touch the rectangle: kept as is
                    continue
                if kind == "zone":
                    parts = []
                    for reg in regions:
                        for sp in subs:
                            poly = sp[:-1] if len(sp) > 1 and sp[0] == sp[-1] else sp
                            for hp in reg:
                                poly = clip(poly, *hp)
                                if len(poly) < 3:
                                    break
                            if len(poly) >= 3:
                                parts.append(fmtp(poly, True))
                    if parts:
                        new.append((" ".join(parts), direction))
                else:
                    runs = []
                    for sp, cl in zip(subs, closed):
                        dense = []
                        for (ax, ay), (bx, by) in zip(sp, sp[1:]):
                            n = max(1, int(math.hypot(bx - ax, by - ay) / .25))
                            dense += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
                        if sp:
                            dense.append(sp[-1])
                        run = []
                        for pt in dense:
                            if is_in(*pt):
                                if len(run) > 1:
                                    runs.append(run)
                                run = []
                            else:
                                run.append(pt)
                        if len(run) > 1:
                            runs.append(run)
                    if runs:
                        new.append((" ".join(fmtp(r, False) for r in runs), direction))
            self.layers[cid] = new
        return self

    def mask_shape(self, d):
        """Erase the LINES already drawn inside the shape `d` (closed path).

        For overlapping shapes: feather over feather, ring over dagger, lock of hair over face.
        Zones are not cut (under a black shape they are covered anyway; for a bare-skin shape
        placed in front, combine with the rectangular `mask` or a reserve).
        """
        polys = [sp for sp in path_subpaths(str(d))[0] if len(sp) > 2]
        if not polys:
            return self
        xs = [q[0] for sp in polys for q in sp]
        ys = [q[1] for sp in polys for q in sp]
        bx1, bx2, by1, by2 = min(xs), max(xs), min(ys), max(ys)

        def is_in(x, y):
            return bx1 < x < bx2 and by1 < y < by2 and inside((x, y), polys)

        for cid, items in self.layers.items():
            if LAYERS[cid][0] != "line":
                continue
            new = []
            for dd, direction in items:
                subs, _ = path_subpaths(dd)
                runs = []
                for sp in subs:
                    dense = []
                    for (ax, ay), (bx, by) in zip(sp, sp[1:]):
                        n = max(1, int(math.hypot(bx - ax, by - ay) / .2))
                        dense += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n)]
                    if sp:
                        dense.append(sp[-1])
                    run = []
                    for pt in dense:
                        if is_in(*pt):
                            if len(run) > 1:
                                runs.append(run)
                            run = []
                        else:
                            run.append(pt)
                    if len(run) > 1:
                        runs.append(run)
                if runs:
                    new.append((" ".join("M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in r) for r in runs), direction))
            self.layers[cid] = new
        return self

    def needle(self, layer, code):
        self.needles[layer] = code
        return self

    def svg(self) -> str:
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:g}mm" height="{self.h:g}mm" '
               f'viewBox="0 0 {self.w:g} {self.h:g}" data-buk-title="{self.title}"'
               + (f' data-buk-placement="{self.placement}"' if self.placement else "") + ">"]
        for cid, (kind, tech, needle, ink, order, _) in sorted(LAYERS.items(), key=lambda kv: kv[1][5]):
            items = self.layers[cid]
            if not items:
                continue
            needle = self.needles.get(cid, needle)
            out.append(f'  <g id="{cid}" data-buk-kind="{kind}" data-technique="{tech}" '
                       f'data-needle="{needle}" data-ink="{ink}" data-order="{order}">')
            for d, direction in items:
                dd = f' data-direction="{direction:g}"' if direction is not None else ""
                if kind == "line":
                    out.append(f'    <path fill="none" stroke="{BLACK}" stroke-width="{STROKE[cid]}" '
                               f'stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')
                else:
                    out.append(f'    <path fill="{FILL[cid]}" fill-rule="evenodd"{dd} d="{d}"/>')
            out.append("  </g>")
        out.append("</svg>")
        return "\n".join(out) + "\n"

    def write(self, path):
        Path(path).write_text(self.svg(), encoding="utf-8")
        return path


# --------------------------------------------------------------------------- pieces

def drop(f: Flash, cx, cy, s, ang=0.0):
    """Blood drop: red, thin outline, white highlight. `s` ~ half-width in mm."""
    p = P(cx, cy, s, ang).M(0, -1.6).C(.2, -.9, 1, -.3, 1, .2).C(1, .8, .55, 1.1, 0, 1.1) \
        .C(-.55, 1.1, -1, .8, -1, .2).C(-1, -.3, -.2, -.9, 0, -1.6).Z()
    f.add("red", p).add("inner", p)
    f.add("highlights", P(cx, cy, s, ang).M(.35, -.15).C(.62, -.05, .62, .35, .45, .45)
          .C(.38, .25, .32, .05, .35, -.15).Z())


def leaf(f: Flash, cx, cy, length, angle=0.0, flip=False):
    """Old school leaf: solid black, central vein and 3 side veins reserved in skin.

    (cx, cy) = attachment point on the stem; the leaf points in the direction `angle`
    (0 = to the right). The veins are holes in the black (even-odd rule), not lines:
    on the skin they are reserve lines.
    """
    L = length
    out = P(cx, cy, L, angle - 90, flip)  # local frame: the leaf grows towards +y
    out.M(0, 0).C(.32, .12, .42, .5, 0, 1).C(-.36, .55, -.34, .14, 0, 0).Z()
    veins = P(cx, cy, L, angle - 90, flip)
    veins.M(.015, .08).C(.06, .4, .04, .7, 0, .9).C(-.035, .7, -.06, .4, -.015, .08).Z()
    for t, side in ((.28, 1), (.44, -1), (.6, 1)):
        veins.M(side * .025, t).Q(side * .1, t + .07, side * .15, t + .2).Q(side * .08, t + .1, side * .025, t + .045).Z()
    f.add("black", f"{out} {veins}")
    f.add("outline", P(cx, cy, L, angle - 90, flip).M(0, 0).C(.32, .12, .42, .5, 0, 1)
          .C(-.36, .55, -.34, .14, 0, 0).Z())


def rose(f: Flash, cx, cy, r, shade=True):
    """Traditional rose seen from 3/4 above, radius `r` mm (see references/motifs/ROSE.md).

    Construction:
      1. scalloped silhouette: 2 back lobes (notch in the middle), 2 side petals with rolled
         tips, 2 bottom lobes;
      2. cup: opening at the top (back rim + front lip), heart as a spiral of "C"s;
      3. front petals: two S curves wrapping the cup, low lip;
      4. folds of the side petals;
      5. shadow: bottom of the cup in solid black, whip under each lip and at the base of each
         petal, always on one side of the line only.
    """
    def p():
        return P(cx, cy, r)

    sil = (p().M(-.38, -.55).C(-.5, -.88, -.1, -.97, 0, -.68).C(.12, -.97, .56, -.9, .45, -.55)
           .C(.78, -.64, 1.0, -.36, .9, -.04).C(1.0, .27, .86, .56, .6, .62)
           .C(.55, .87, .24, .97, .04, .83).C(-.2, 1.0, -.62, .9, -.62, .62)
           .C(-.9, .56, -1.02, .2, -.9, -.07).C(-.99, -.4, -.72, -.64, -.38, -.55).Z())
    f.add("red", sil)
    f.add("outline", sil)

    # Cup: back rim + front lip.
    back = p().M(-.42, -.38).C(-.35, -.64, .35, -.64, .42, -.38)
    lip = p().M(-.42, -.38).C(-.38, -.1, .38, -.1, .42, -.38)
    f.add("outline", back).add("outline", lip)
    # Heart: two nested "C"s.
    f.add("inner", p().M(.26, -.42).C(.2, -.55, -.18, -.55, -.22, -.42).C(-.26, -.3, .02, -.26, .1, -.36))
    f.add("details", p().M(.04, -.42).C(.0, -.47, -.1, -.46, -.1, -.4))
    # Front S petals + low lip.
    f.add("inner", p().M(-.42, -.36).C(-.62, -.12, -.6, .2, -.33, .33))
    f.add("inner", p().M(.42, -.36).C(.72, .0, .5, .46, .04, .47).C(-.1, .47, -.16, .38, -.07, .32))
    f.add("inner", p().M(-.62, .62).C(-.32, .46, .3, .46, .6, .62))
    # Folds of the side and back petals.
    f.add("inner", p().M(-.9, -.07).C(-.76, -.05, -.64, .02, -.58, .12))
    f.add("inner", p().M(.9, -.04).C(.76, -.02, .65, .05, .6, .14))
    f.add("details", p().M(0, -.68).C(-.02, -.62, .0, -.58, .04, -.55))

    if shade:
        f.add("black-fine", p().M(-.42, -.38).C(-.35, -.64, .35, -.64, .42, -.38)
              .C(.3, -.5, -.3, -.5, -.42, -.38).Z())
        f.add("shading", p().M(-.42, -.36).C(-.38, -.1, .38, -.1, .42, -.36)
              .C(.42, .02, -.42, .02, -.42, -.36).Z(), direction=90)
        f.add("shading", p().M(-.42, -.4).C(-.35, -.64, .35, -.64, .42, -.4)
              .C(.38, -.78, -.38, -.78, -.42, -.4).Z(), direction=-90)
        f.add("shading", p().M(-.61, .61).C(-.31, .45, .29, .45, .59, .61)
              .C(.3, .3, -.3, .3, -.61, .61).Z(), direction=-90)
        f.add("shading", p().M(-.9, -.07).C(-.76, -.05, -.64, .02, -.58, .12)
              .C(-.66, .26, -.84, .2, -.9, -.07).Z(), direction=135)
        f.add("shading", p().M(.9, -.04).C(.76, -.02, .65, .05, .6, .14)
              .C(.68, .28, .86, .22, .9, -.04).Z(), direction=45)
        f.add("shading", p().M(-.33, .33).C(-.6, .2, -.62, -.12, -.42, -.34)
              .C(-.5, -.05, -.45, .2, -.33, .33).Z(), direction=0)
        f.add("shading", p().M(.04, .47).C(.5, .46, .72, .0, .43, -.33)
              .C(.58, .02, .42, .36, .04, .47).Z(), direction=180)
    f.add("highlights", p().M(-.42, -.7).C(-.34, -.82, -.18, -.84, -.1, -.78).C(-.2, -.77, -.3, -.73, -.37, -.65)
          .C(-.42, -.64, -.45, -.67, -.42, -.7).Z())
    f.add("highlights", p().M(.72, -.42).C(.8, -.38, .86, -.28, .86, -.18).C(.82, -.26, .76, -.33, .7, -.38)
          .C(.68, -.4, .69, -.43, .72, -.42).Z())


def banner(f: Flash, x1, x2, y, h, fold=6.0):
    """Horizontal banner from x1 to x2, height h, folded ends with a swallowtail.

    The background stays bare skin (for the lettering); the folds are solid black, the
    underside of the folds is shaded.
    """
    cy = y
    top, bot = cy - h / 2, cy + h / 2
    # Slightly arched central band.
    band = (f"M{x1 + fold:.2f} {top:.2f} C{(x1 + x2) / 2 - 10:.2f} {top - 2:.2f} {(x1 + x2) / 2 + 10:.2f} {top - 2:.2f} "
            f"{x2 - fold:.2f} {top:.2f} L{x2 - fold:.2f} {bot:.2f} C{(x1 + x2) / 2 + 10:.2f} {bot - 2:.2f} "
            f"{(x1 + x2) / 2 - 10:.2f} {bot - 2:.2f} {x1 + fold:.2f} {bot:.2f} Z")
    f.add("outline", band)
    for side in (-1, 1):
        xe = x1 if side < 0 else x2
        xi = x1 + fold if side < 0 else x2 - fold
        # Tail (sticks out below, V-cut).
        ya, yb = top + h * .35, bot + h * .35
        tail = (f"M{xi:.2f} {ya:.2f} L{xe:.2f} {ya:.2f} L{xe - side * h * .3:.2f} {(ya + yb) / 2:.2f} "
                f"L{xe:.2f} {yb:.2f} L{xi:.2f} {yb:.2f} Z")
        f.add("outline", tail)
        # Start of the tail in solid black: the ribbon passes behind the band.
        tuck = (f"M{xi:.2f} {ya:.2f} L{xi + side * fold * .45:.2f} {ya:.2f} "
                  f"L{xi + side * fold * .45:.2f} {yb:.2f} L{xi:.2f} {yb:.2f} Z")
        f.add("black-fine", tuck)
        f.add("inner", f"M{xi + side * fold * .45:.2f} {ya:.2f} L{xi + side * fold * .45:.2f} {yb:.2f}")


def nautical_star(f: Flash, cx, cy, r, ang=-90):
    """5-point nautical star: each point half black, half red."""
    ri = r * .42
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else ri
        a = math.radians(ang + i * 36)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    outline = "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + " Z"
    f.add("outline", outline)
    for i in range(5):
        tip = pts[2 * i]
        left, right = pts[2 * i - 1], pts[2 * i + 1]
        f.add("black", f"M{cx:.2f} {cy:.2f} L{left[0]:.2f} {left[1]:.2f} L{tip[0]:.2f} {tip[1]:.2f} Z")
        f.add("red", f"M{cx:.2f} {cy:.2f} L{tip[0]:.2f} {tip[1]:.2f} L{right[0]:.2f} {right[1]:.2f} Z")
        f.add("inner", f"M{cx:.2f} {cy:.2f} L{tip[0]:.2f} {tip[1]:.2f}")


def swallow(f: Flash, cx, cy, L, ang=0.0, flip=False):
    """Traditional diving swallow, head to the left, wingspan ~ `L` mm.

    Grammar (see references/motifs/SWALLOW.md): wings swept back (never spread flat),
    clearly forked tail (the most recognizable feature), red throat, belly in reserved skin,
    back and wings in solid black with feathers separated by reserves, eye = a black dot
    with a highlight. `flip=True` mirrors it (for a facing pair).
    """
    def p():
        return P(cx, cy, L, ang, flip)

    # Upper wing (back and up), trailing edge scalloped into 3 feathers.
    upper_wing = (p().M(-.18, -.08).C(-.05, -.3, .3, -.5, .62, -.58).C(.52, -.48, .48, -.42, .46, -.38)
              .C(.5, -.36, .5, -.3, .38, -.27).C(.42, -.24, .4, -.18, .28, -.17)
              .C(.3, -.12, .24, -.06, .12, -.06).Z())
    # Lower wing (back and down).
    lower_wing = (p().M(-.1, .1).C(.05, .25, .3, .42, .55, .5).C(.48, .38, .46, .34, .43, .3)
              .C(.46, .26, .42, .2, .32, .2).C(.34, .15, .28, .12, .16, .12).Z())
    # Body: round head, throat, belly, tail attachment.
    body = (p().M(-.62, -.02).C(-.6, -.16, -.42, -.2, -.32, -.12).C(-.12, -.1, .12, -.04, .3, .04)
             .C(.12, .14, -.12, .16, -.3, .12).C(-.45, .12, -.6, .1, -.62, -.02).Z())
    # Forked tail: two long feathers.
    tail = (p().M(.26, .02).C(.45, .0, .7, -.08, .88, -.12).C(.72, -.02, .55, .06, .46, .08)
             .C(.6, .14, .76, .22, .86, .32).C(.66, .26, .45, .18, .26, .1).Z())
    beak = p().M(-.62, -.05).L(-.74, -.02).L(-.61, .02).Z()
    # Color zones.
    throat = p().M(-.6, .02).C(-.52, .1, -.4, .12, -.3, .12).C(-.32, .03, -.42, -.02, -.48, -.04).C(-.54, -.04, -.58, -.02, -.6, .02).Z()
    cap = p().M(-.62, -.02).C(-.6, -.16, -.42, -.2, -.32, -.12).C(-.4, -.1, -.5, -.09, -.62, -.04).Z()
    back = p().M(-.32, -.12).C(-.12, -.1, .12, -.04, .3, .04).C(.1, -.01, -.12, -.04, -.32, -.12).Z()
    upper_feathers = [(.12, -.07, .22, -.2, .36, -.33, .52, -.45), (.27, -.18, .34, -.26, .42, -.32, .5, -.37),
                (.0, -.09, .1, -.14, .16, -.17, .22, -.19)]
    lower_feathers = [(.16, .13, .26, .22, .36, .3, .47, .36), (.0, .11, .1, .15, .16, .17, .22, .18)]
    tail_feathers = [(.42, .07, .55, .04, .68, -.02, .8, -.08), (.42, .11, .55, .15, .68, .21, .78, .27)]
    for zone, ps in ((upper_wing, upper_feathers), (lower_wing, lower_feathers), (tail, tail_feathers)):
        d = str(zone)
        for c in ps:
            d += " " + str(reserve(p(), *c))
        f.add("black", d)
    for z in (cap, back, beak):
        f.add("black", z)
    f.add("red", throat)
    for z in (upper_wing, lower_wing, body, tail, beak):
        f.add("outline", z)
    # Eye + highlight, throat line.
    eye = p().M(-.5, -.035).C(-.5, -.06, -.455, -.06, -.455, -.035).C(-.455, -.01, -.5, -.01, -.5, -.035).Z()
    f.add("black-fine", eye).add("details", eye)
    f.add("highlights", p().M(-.473, -.045).C(-.473, -.052, -.462, -.052, -.462, -.045).C(-.462, -.038, -.473, -.038, -.473, -.045).Z())
    f.add("inner", p().M(-.6, .02).C(-.52, .1, -.4, .12, -.3, .12))
    f.add("shading", p().M(-.3, .12).C(-.12, .16, .12, .14, .26, .06).C(.1, .1, -.12, .11, -.3, .12).Z(), direction=-90)
