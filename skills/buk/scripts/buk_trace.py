#!/usr/bin/env python3
"""Turn a photo / sketch into a base SVG under the buk contract (to be redrawn afterwards).

What it reads in the image:
  - red                                  → solid-red zone;
  - yellow / gold                        → skin (no such color in buk);
  - dark masses, wider than a liner line → solid-black zone;
  - hatching or stipple (close strokes)  → whip or pepper zone, with the direction of the fade;
  - the remaining thin strokes           → lining lines, on their center;
  - the silhouette                       → bold-line line.
Contours are fitted with curves, not straight segments. The result is still a base: buk looks at
it and redraws it according to OLD_SCHOOL_DESIGN.md.

Usage: python3 buk_trace.py sketch.jpg --width-mm 80 [--out base.svg] [--title "Rose"] [--no-red]
Dependencies: opencv-python-headless, numpy (pip install -r requirements-trace.txt)
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from xml.sax.saxutils import quoteattr

try:
    import cv2
    import numpy as np
except ImportError:  # pragma: no cover
    sys.exit("buk_trace needs OpenCV: pip install opencv-python-headless numpy")

from buk_flash_import import BLACK, RED, join_ends, polylines, rdp, skeleton, smooth_d, soften

PX_PER_MM = 20
LINER_MM = 1.5      # a dark shape narrower than this is line work
MASS_MM = 2.4       # a dark shape is a mass to fill when it gets wider than this somewhere
HATCH_GAP_MM = 1.2  # strokes closer than this to each other are shading, not lines
HATCH_MIN_MM = 2.4  # smallest width of a shaded area
HATCH_MIN_AREA_MM2 = 10.0
HATCH_MIN_MARKS = 4  # starting point: fewer separate strokes or dots than this is a line junction
HATCH_MAX_BRANCHY = 0.25  # starting point: share of an area's ink in forked marks above which it is no shading
FADE_MIN = 0.2       # starting point: density change across a shaded area, relative to its mean, that is a fade


def disc(mm: float) -> "np.ndarray":
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(3, int(mm * PX_PER_MM)) | 1,) * 2)


def curve_paths(mask: "np.ndarray", eps_mm: float, min_area_mm2: float) -> list[str]:
    """One closed Bezier path per outer contour of `mask` (its holes included, evenodd), in mm."""
    cnts, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    kernel = cv2.getGaussianKernel(int(0.5 * PX_PER_MM) | 1, 0.18 * PX_PER_MM).ravel()
    pad = len(kernel) // 2
    shapes: dict[int, list[str]] = {}
    # outer contours first: a hole is only kept with an outer contour that was kept
    for i in sorted(range(len(cnts)), key=lambda i: hier[0][i][3] >= 0):
        c, parent = cnts[i], int(hier[0][i][3])
        if cv2.contourArea(c) < (min_area_mm2 if parent < 0 else 0.15) * PX_PER_MM ** 2 or len(c) <= 2 * pad:
            continue
        if parent >= 0 and parent not in shapes:
            continue
        pts = c[:, 0, :].astype(np.float64)
        smooth = np.stack([np.convolve(np.r_[pts[-pad:, k], pts[:, k], pts[:pad, k]], kernel, "valid")
                           for k in (0, 1)], 1)
        a = cv2.approxPolyDP(smooth.astype(np.float32).reshape(-1, 1, 2), eps_mm * PX_PER_MM, True).reshape(-1, 2)
        if len(a) >= 3:
            shapes.setdefault(i if parent < 0 else parent, []).append(
                smooth_d([(x / PX_PER_MM, y / PX_PER_MM) for x, y in a.tolist()], closed=True))
    return [" ".join(shapes[i]) for i in sorted(shapes)]


def shading_zones(thin: "np.ndarray", hatch: "np.ndarray", eps_mm: float) -> dict[str, list[tuple[str, int | None]]]:
    """Each shaded area → (path, direction of the fade in degrees) under "whip" or "pepper"."""
    out: dict[str, list[tuple[str, int | None]]] = {"whip": [], "pepper": []}
    n, labels = cv2.connectedComponents(hatch)
    for i in range(1, n):
        area = (labels == i).astype(np.uint8) * 255
        paths = curve_paths(area, eps_mm, 0)
        # dots are as long as they are wide, hatch strokes are not
        ink = cv2.bitwise_and(thin, area)
        marks, _ = cv2.findContours(ink, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        ratios = [max(w, h) / max(1.0, min(w, h)) for (_, (w, h), _) in map(cv2.minAreaRect, marks)]
        technique = "pepper" if ratios and float(np.median(ratios)) < 2.0 else "whip"
        # density of this area's own marks: a line next to it must not tilt the fade
        density = cv2.GaussianBlur(ink.astype(np.float32), (0, 0), PX_PER_MM)
        gy, gx = np.gradient(density)
        inside = area > 0
        fx, fy = -float(gx[inside].mean()), -float(gy[inside].mean())  # from dense to light
        # change of density across the area, relative to its mean density: under FADE_MIN, even shading
        fade = math.hypot(fx, fy) * math.sqrt(inside.sum()) / float(density[inside].mean())
        direction = round(math.degrees(math.atan2(fy, fx))) % 360 if fade > FADE_MIN else None
        out[technique] += [(p, direction) for p in paths]
    return out


def one_pixel_wide(sk: "np.ndarray") -> "np.ndarray":
    """Drop the corner pixel of every stair step: a diagonal run then has two neighbors per pixel,
    so `polylines` no longer sees a junction at each step and cuts the line in crumbs."""
    s = (sk > 0).astype(np.uint8)
    at = lambda dy, dx: np.roll(s, (-dy, -dx), (0, 1))  # noqa: E731  value of the neighbor at (dy, dx)
    for (ay, ax), (by, bx) in (((-1, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (0, -1)), ((0, -1), (-1, 0))):
        corner = (s == 1) & (at(ay, ax) == 1) & (at(by, bx) == 1)
        alone = (at(-ay, -ax) == 0) & (at(-by, -bx) == 0) & (at(-ay - by, -ax - bx) == 0)
        s[corner & alone] = 0
    return s * 255


def center_lines(lines: "np.ndarray", silhouette_edge: "np.ndarray", eps_mm: float) -> list[str]:
    """Thin strokes → open Bezier paths on their center, minus what the thick outline already draws."""
    sk = one_pixel_wide(skeleton(lines))
    sk[silhouette_edge > 0] = 0
    out = []
    for pl in join_ends([pl for pl in polylines(sk) if len(pl) >= 4], gap=0.6 * PX_PER_MM):
        if len(pl) < 1.2 * PX_PER_MM:
            continue
        loop = math.dist(pl[0], pl[-1]) <= 2  # a closed stroke (a ring, a heart): rdp needs two distinct ends
        pl, eps = soften(pl, 7), eps_mm * PX_PER_MM
        pl = rdp(pl[:len(pl) // 2 + 1], eps)[:-1] + rdp(pl[len(pl) // 2:], eps) if loop else rdp(pl, eps)
        out.append(smooth_d([(x / PX_PER_MM, y / PX_PER_MM) for x, y in pl], closed=loop))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--width-mm", type=float, default=80, help="design width in mm")
    ap.add_argument("--out", help="output SVG (default: <image>.trace.svg)")
    ap.add_argument("--title", help="flash title (default: <image name> (traced))")
    ap.add_argument("--no-red", action="store_true", help="do not look for red")
    ap.add_argument("--simplify", type=float, default=0.05, help="curve fitting tolerance in mm")
    a = ap.parse_args()

    img = cv2.imread(a.image)
    if img is None:
        sys.exit(f"Cannot read {a.image}")
    h, w = img.shape[:2]
    W = int(a.width_mm * PX_PER_MM)
    H = int(h * W / w)
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if W < w else cv2.INTER_CUBIC)
    img = cv2.GaussianBlur(img, (0, 0), 0.12 * PX_PER_MM)
    hue, sat, val = cv2.split(cv2.cvtColor(img, cv2.COLOR_BGR2HSV))
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    red = np.zeros_like(gray)
    if not a.no_red:
        red = (((hue <= 10) | (hue >= 170)) & (sat > 90) & (val > 60)).astype(np.uint8) * 255
        red = cv2.morphologyEx(red, cv2.MORPH_OPEN, disc(0.5))
    gray[(hue >= 9) & (hue <= 38) & (sat > 50) & (val > 85)] = 255  # yellow / gold → skin
    gray[red > 0] = 255
    _, dark = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    dark = cv2.morphologyEx(dark, cv2.MORPH_OPEN, disc(0.25))

    # A mass is what stays wider than a liner line and reaches MASS_MM somewhere: a line whose
    # width hovers around one threshold is then all line or all mass, never cut in pieces.
    wide = cv2.morphologyEx(dark, cv2.MORPH_OPEN, disc(LINER_MM))
    n, labels = cv2.connectedComponents(wide)
    filled = np.unique(labels[cv2.morphologyEx(dark, cv2.MORPH_OPEN, disc(MASS_MM)) > 0])
    wide[~np.isin(labels, filled[filled > 0])] = 0
    masses = cv2.bitwise_and(dark, cv2.dilate(wide, disc(LINER_MM / 2)))
    thin = cv2.bitwise_and(dark, cv2.bitwise_not(masses))
    hatch = cv2.morphologyEx(cv2.morphologyEx(thin, cv2.MORPH_CLOSE, disc(HATCH_GAP_MM)), cv2.MORPH_OPEN, disc(HATCH_MIN_MM))
    hatch = cv2.bitwise_and(hatch, cv2.bitwise_not(masses))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(hatch)
    # Lines converging at a junction also close into a wide patch, but their strokes are joined:
    # shading is several separate marks.
    # shortcut: hatch strokes all hanging from one line count as one mark and stay lines; erode the
    # area before counting if real flashes lose shading that way.
    _, mark_labels = cv2.connectedComponents(cv2.bitwise_and(thin, hatch))
    pairs = np.unique(np.stack([labels[mark_labels > 0], mark_labels[mark_labels > 0]]), axis=1)
    marks = np.bincount(pairs[0], minlength=n)
    small = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] < HATCH_MIN_AREA_MM2 * PX_PER_MM ** 2
             or marks[i] < HATCH_MIN_MARKS]
    hatch[np.isin(labels, small)] = 0  # too small or too few marks to be shading: its strokes stay lines
    # Dense engraving strokes can run into forked blots. Reject only the affected patch:
    # a bowed stroke without forks, or stipple elsewhere in the drawing, is still shading.
    if hatch.any():
        ink = cv2.bitwise_and(thin, hatch)
        half = cv2.resize(ink, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
        sk = (one_pixel_wide(skeleton(cv2.threshold(half, 100, 255, cv2.THRESH_BINARY)[1])) > 0).astype(np.uint8)
        forks = (sk > 0) & (cv2.filter2D(sk, -1, np.ones((3, 3), np.float32)) >= 4)  # center + 3 neighbors
        at = cv2.resize(forks.astype(np.uint8), ink.shape[::-1], interpolation=cv2.INTER_NEAREST)
        at = cv2.dilate(at, np.ones((3, 3), np.uint8))
        forked = np.isin(mark_labels, np.unique(mark_labels[(at > 0) & (ink > 0)])) & (ink > 0)
        share = np.bincount(labels[forked], minlength=n) / np.maximum(np.bincount(labels[ink > 0], minlength=n), 1)
        hatch[(share > HATCH_MAX_BRANCHY)[labels]] = 0
    lines = cv2.bitwise_and(thin, cv2.bitwise_not(cv2.dilate(hatch, disc(0.3))))

    silhouette = cv2.morphologyEx(dark | red, cv2.MORPH_CLOSE, disc(0.75))
    sil_cnts, _ = cv2.findContours(silhouette, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    sil_cnts = [c for c in sil_cnts if cv2.contourArea(c) >= 20 * PX_PER_MM ** 2]
    silhouette = np.zeros_like(dark)
    cv2.drawContours(silhouette, sil_cnts, -1, 255, -1)
    edge = np.zeros_like(dark)
    cv2.drawContours(edge, sil_cnts, -1, 255, int(MASS_MM * PX_PER_MM))

    zones = shading_zones(thin, hatch, a.simplify)
    wmm, hmm = W / PX_PER_MM, H / PX_PER_MM
    title = a.title or f"{Path(a.image).stem} (traced)"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{wmm:g}mm" height="{hmm:g}mm" '
           f'viewBox="0 0 {wmm:g} {hmm:g}" data-buk-title={quoteattr(title)}>',
           "  <!-- Automatic base: look at it and redraw before generating the stencils. -->"]

    def zone(id_, technique, needle, ink, order, fill, shapes):
        if shapes:
            out.append(f'  <g id="trace-{id_}" data-buk-kind="zone" data-technique="{technique}" data-needle="{needle}" '
                       f'data-ink="{ink}" data-order="{order}">')
            for d, direction in shapes:
                turn = "" if direction is None else f' data-direction="{direction}"'
                out.append(f'    <path fill="{fill}" fill-rule="evenodd"{turn} d="{d}"/>')
            out.append("  </g>")

    def line(id_, technique, needle, order, width, paths):
        if paths:
            out.append(f'  <g id="trace-{id_}" data-buk-kind="line" data-technique="{technique}" data-needle="{needle}" '
                       f'data-ink="black" data-order="{order}">')
            out.extend(f'    <path fill="none" stroke="{BLACK}" stroke-width="{width}" stroke-linecap="round" '
                       f'stroke-linejoin="round" d="{d}"/>' for d in paths)
            out.append("  </g>")

    zone("red", "solid-red", "RM11", "red", 5, RED, [(d, None) for d in curve_paths(red, a.simplify, 2.0)])
    zone("shading", "whip", "RM9", "black", 3, BLACK, zones["whip"])
    zone("pepper", "pepper", "RL7", "black", 3, BLACK, zones["pepper"])
    zone("black", "solid-black", "RM13", "black", 4, BLACK, [(d, None) for d in curve_paths(masses, a.simplify, 1.0)])
    line("inner", "lining", "RL7", 2, 1.0, center_lines(lines, edge, a.simplify))
    line("outline", "bold-line", "RL11", 1, 1.4, curve_paths(silhouette, a.simplify, 20))
    out.append("</svg>")
    dest = Path(a.out) if a.out else Path(a.image).with_suffix(".trace.svg")
    dest.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(dest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
