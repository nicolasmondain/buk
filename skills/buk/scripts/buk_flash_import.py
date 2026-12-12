#!/usr/bin/env python3
"""Convert a motif from a flash sheet (photo/scan) into a flash under the buk contract.

This is the recommended way to make a quality flash: start from a REAL traditional drawing
(public domain flash sheet, the person's own sketch) rather than drawing point by point.

What the script does:
  1. detects black ink, red, blue and green on the paper (Lab space);
  2. pen line → skeleton → smoothed center lines, needle thickness (lining RL7);
  3. outer silhouette → smoothed thick outline (bold-line RL11);
  4. fills: red → solid-red; thick black and green → solid-black (green does not exist in
     buk); blue → whip (the blue of old flashes becomes black shading);
  5. writes an SVG in mm under the buk contract (validated by buk_validate.py).

Usage:
  python3 buk_flash_import.py sheet.jpg --crop x0 y0 x1 y1 --width-mm 70 --title "Rose" -o rose.svg
  (--crop in pixels of the original image)

Dependencies: opencv-contrib (ximgproc) or scikit-image, numpy.
Only use on images you have the rights to: public domain (CC0), your own drawings.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

try:
    import cv2
    import numpy as np
except ImportError:  # pragma: no cover
    sys.exit("pip install opencv-contrib-python-headless numpy")

BLACK, RED = "#111111", "#C1121F"


# --------------------------------------------------------------------------- masks

def masks(img, line_px=5):
    """Return (lines, solid_black, red, blue, green).

    Pen lines are isolated by a "black-hat" on luminance: whatever is darker than its
    immediate neighborhood, whether the background is paper or a red fill.
    """
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.int16)
    L, A, B = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    # Everything is measured against the paper (yellow, brown, cream…): median color of the light pixels.
    light = L > np.percentile(L, 55)
    paper, pA, pB = float(np.median(L[light])), float(np.median(A[light])), float(np.median(B[light]))
    dA, dB = A - pA, B - pB
    k = max(9, int(line_px * 3) | 1)
    bh = cv2.morphologyEx(L.astype(np.uint8), cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    # Otsu threshold on the black-hat response: separates the line from the paper grain.
    vals = bh[bh > 4].astype(np.uint8)
    otsu = cv2.threshold(vals.reshape(-1, 1), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[0] if vals.size else 20
    thresh = max(16, otsu)
    red = (dA > 18) & (dA > np.abs(dB) * .45)
    lines = (bh > thresh) | ((bh > thresh * .7) & red)
    solid_black = (L < paper * .4) & (dA < 16)
    blue = (dB < -9) & (dA < 8) & (L < paper * .95) & (L > paper * .3)
    green = (dA < -8) & (L < paper * .95) & (L > paper * .3)
    return lines, solid_black, red, blue, green


def clean(m, opn=2, cls=3, min_area=30):
    m = m.astype(np.uint8) * 255
    if cls:
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((cls, cls), np.uint8))
    if opn:
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((opn, opn), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    out = np.zeros_like(m)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= min_area:
            out[lab == i] = 255
    return out


def drop_edge(m, margin=3, share=.2):
    """Remove components touching the frame edge (eyelets, cut-off neighboring motif)."""
    m = m.astype(np.uint8)
    if m.max() == 1:
        m = m * 255
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    h, w = m.shape
    out = m.copy()
    if n <= 1:
        return out
    largest = stats[1:, cv2.CC_STAT_AREA].max()
    for i in range(1, n):
        x, y, ww, hh, area = stats[i]
        touches = x <= margin or y <= margin or x + ww >= w - margin or y + hh >= h - margin
        if touches and area < share * largest:  # small piece cut by the frame: not the motif
            out[lab == i] = 0
    return out


def _zhang_suen(m):
    """Zhang-Suen skeletonization in pure numpy (fallback without opencv-contrib or scikit-image)."""
    img = (m > 0).astype(np.uint8)
    img = np.pad(img, 1)
    while True:
        changed = False
        for step in (0, 1):
            P = img
            p2, p3, p4 = P[:-2, 1:-1], P[:-2, 2:], P[1:-1, 2:]
            p5, p6, p7 = P[2:, 2:], P[2:, 1:-1], P[2:, :-2]
            p8, p9 = P[1:-1, :-2], P[:-2, :-2]
            c = P[1:-1, 1:-1]
            nb = [p2, p3, p4, p5, p6, p7, p8, p9]
            B = sum(x.astype(np.int16) for x in nb)
            seq = nb + [p2]
            A = sum(((seq[i] == 0) & (seq[i + 1] == 1)).astype(np.int16) for i in range(8))
            if step == 0:
                cond = (p2 * p4 * p6 == 0) & (p4 * p6 * p8 == 0)
            else:
                cond = (p2 * p4 * p8 == 0) & (p2 * p6 * p8 == 0)
            rm = (c == 1) & (B >= 2) & (B <= 6) & (A == 1) & cond
            if rm.any():
                img[1:-1, 1:-1][rm] = 0
                changed = True
        if not changed:
            break
    return (img[1:-1, 1:-1] * 255).astype(np.uint8)


def skeleton(m):
    if hasattr(cv2, "ximgproc"):
        return cv2.ximgproc.thinning(m, thinningType=cv2.ximgproc.THINNING_ZHANGSUEN)
    try:
        from skimage.morphology import skeletonize
        return (skeletonize(m > 0) * 255).astype(np.uint8)
    except ImportError:
        return _zhang_suen(m)


# --------------------------------------------------------------------------- geometry

NB = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]


def polylines(sk):
    """Skeleton (pixels) → list of polylines, split at junctions."""
    ys, xs = np.nonzero(sk)
    pts = set(zip(xs.tolist(), ys.tolist()))

    def neighbors(p):
        x, y = p
        return [(x + dx, y + dy) for dx, dy in NB if (x + dx, y + dy) in pts]
    deg = {p: len(neighbors(p)) for p in pts}
    seen = set()
    plines = []

    def walk(a, b):
        line = [a, b]
        seen.add(frozenset((a, b)))
        prev, cur = a, b
        while deg[cur] == 2:
            nxt = [q for q in neighbors(cur) if q != prev and frozenset((cur, q)) not in seen]
            if not nxt:
                break
            seen.add(frozenset((cur, nxt[0])))
            prev, cur = cur, nxt[0]
            line.append(cur)
        return line
    for p in pts:
        if deg[p] != 2:
            for q in neighbors(p):
                if frozenset((p, q)) not in seen:
                    plines.append(walk(p, q))
    for p in pts:  # closed loops without an endpoint
        for q in neighbors(p):
            if frozenset((p, q)) not in seen:
                plines.append(walk(p, q))
    return plines


def join_ends(plines, gap, angle_max=55):
    """Join polyline ends that are close and roughly aligned (broken pen line).

    Greedy: all candidate end pairs are sorted by distance once.
    """
    cosmax = math.cos(math.radians(angle_max))

    def dirn(pl, end):
        a, b = (pl[-1], pl[max(0, len(pl) - 6)]) if end else (pl[0], pl[min(len(pl) - 1, 5)])
        dx, dy = a[0] - b[0], a[1] - b[1]
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n
    ends = []
    for i, pl in enumerate(plines):
        for end in (False, True):
            ends.append((i, end, pl[-1] if end else pl[0], dirn(pl, end)))
    cand = []
    cell = {}
    for k, (_, _, p, _) in enumerate(ends):
        cell.setdefault((int(p[0] // gap), int(p[1] // gap)), []).append(k)
    for k, (i, fa, pa, da) in enumerate(ends):
        cx, cy = int(pa[0] // gap), int(pa[1] // gap)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for m in cell.get((cx + dx, cy + dy), []):
                    j, fb, pb, db = ends[m]
                    if m <= k or j == i:
                        continue
                    d = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
                    if d == 0 or d > gap:
                        continue
                    ux, uy = (pb[0] - pa[0]) / d, (pb[1] - pa[1]) / d
                    if da[0] * ux + da[1] * uy > cosmax and -(db[0] * ux + db[1] * uy) > cosmax:
                        cand.append((d, k, m))
    cand.sort()
    # Each end is used only once: lines form paths (or loops).
    link = {}
    for _, k, m in cand:
        if k in link or m in link:
            continue
        link[k], link[m] = m, k
    n = len(plines)
    seen = set()

    def follow(start, first_end):
        """first_end: 0 if the line is taken in its own direction, 1 if reversed."""
        chain, cur, entry = [], start, first_end
        while cur not in seen:
            seen.add(cur)
            pl = plines[cur] if entry == 0 else plines[cur][::-1]
            chain += pl
            exit_ = 2 * cur + (1 - entry)
            if exit_ not in link:
                break
            m = link[exit_]
            cur, entry = m // 2, m % 2
        return chain
    out = []
    for i in range(n):  # paths: start from a line with a free end
        if i in seen:
            continue
        if 2 * i not in link:
            out.append(follow(i, 0))
        elif 2 * i + 1 not in link:
            out.append(follow(i, 1))
    for i in range(n):  # remaining loops
        if i not in seen:
            out.append(follow(i, 0))
    return out


def soften(pl, w=5):
    """Moving average over the points (removes skeleton jitter), ends kept."""
    if len(pl) <= w:
        return pl
    a = np.array(pl, float)
    k = np.ones(w) / w
    xs = np.convolve(np.pad(a[:, 0], w // 2, mode="edge"), k, mode="valid")
    ys = np.convolve(np.pad(a[:, 1], w // 2, mode="edge"), k, mode="valid")
    out = list(zip(xs.tolist(), ys.tolist()))
    out[0], out[-1] = pl[0], pl[-1]
    return out


def rdp(pts, eps):
    if len(pts) < 3:
        return pts
    a, b = np.array(pts[0], float), np.array(pts[-1], float)
    ab = b - a
    n = np.hypot(*ab) or 1e-9
    d = [abs(ab[0] * (p[1] - a[1]) - ab[1] * (p[0] - a[0])) / n for p in pts[1:-1]]
    i = int(np.argmax(d)) + 1
    if d[i - 1] > eps:  # noqa: SIM108
        return rdp(pts[:i + 1], eps)[:-1] + rdp(pts[i:], eps)
    return [pts[0], pts[-1]]


def smooth_d(pts, closed=False, k=1 / 6):
    """Polyline → Bezier path (Catmull-Rom). Coordinates already in mm."""
    if len(pts) < 2:
        return ""
    if closed and pts[0] == pts[-1]:
        pts = pts[:-1]
    n = len(pts)
    f = lambda p: f"{p[0]:.2f} {p[1]:.2f}"  # noqa: E731
    d = ["M" + f(pts[0])]
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[i - 1] if (closed or i > 0) else pts[i]
        p1, p2 = pts[i], pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) * k, p1[1] + (p2[1] - p0[1]) * k)
        c2 = (p2[0] - (p3[0] - p1[0]) * k, p2[1] - (p3[1] - p1[1]) * k)
        d.append("C" + " ".join((f(c1), f(c2), f(p2))))
    if closed:
        d.append("Z")
    return " ".join(d)


def zone_contours(m, s, eps_px):
    """Mask → path (with holes, evenodd) in mm."""
    cnts, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    parts = []
    for c in cnts:
        if cv2.contourArea(c) < 25:
            continue
        a = cv2.approxPolyDP(c, eps_px, True).reshape(-1, 2)
        if len(a) < 3:
            continue
        parts.append(smooth_d([(x * s, y * s) for x, y in a.tolist()], closed=True))
    return " ".join(parts)


# --------------------------------------------------------------------------- conversion

def convert(img, width_mm, title, placement="", line_mm=0.8, outline_mm=1.4):
    h0, w0 = img.shape[:2]
    up = max(1.0, 900 / max(h0, w0))  # work at ~900 px for a clean skeleton
    img = cv2.resize(img, (round(w0 * up), round(h0 * up)), interpolation=cv2.INTER_CUBIC)
    img = cv2.bilateralFilter(img, 7, 40, 7)
    h, w = img.shape[:2]
    s = width_mm / w  # mm per pixel
    pen, solid_black, red, blue, green = masks(img, line_px=4 * up)
    line_mask = clean(pen, opn=0, cls=5, min_area=int(40 * up))
    line_mask = drop_edge(line_mask)
    solid_black = drop_edge(solid_black.astype(np.uint8) * 255, share=10) > 0  # a black fill on the edge = eyelet
    thick = clean(solid_black, opn=7, cls=3, min_area=int(300 * up))
    line_mask = cv2.subtract(line_mask, cv2.dilate(thick, np.ones((3, 3), np.uint8), iterations=2))
    ink = cv2.bitwise_or(line_mask, thick)
    dist = cv2.distanceTransform(line_mask, cv2.DIST_L2, 5)
    line_px = float(np.percentile(dist[dist > 0], 75) * 2) if (dist > 0).any() else 3.0

    red_m = clean((drop_edge(red) > 0) | ((cv2.dilate(red.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0) & (line_mask > 0)),
                      opn=3, cls=9, min_area=int(60 * up))
    blue_m = clean(blue & ~(red_m > 0) & ~solid_black, opn=3, cls=7, min_area=int(80 * up))
    green_m = clean(green & ~(red_m > 0) & ~solid_black, opn=3, cls=7, min_area=int(80 * up))
    black_m = cv2.bitwise_or(thick, green_m)

    # Silhouette: everything drawn, holes filled.
    allm = cv2.bitwise_or(cv2.bitwise_or(ink, red_m), cv2.bitwise_or(blue_m, green_m))
    allm = cv2.morphologyEx(allm, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    sil_c, _ = cv2.findContours(allm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    sil_c = [c for c in sil_c if cv2.contourArea(c) > 0.01 * h * w]
    sil = np.zeros_like(allm)
    cv2.drawContours(sil, sil_c, -1, 255, -1)
    edge = np.zeros_like(allm)
    cv2.drawContours(edge, sil_c, -1, 255, int(max(6, line_px * 3.2)))

    # Inner line: skeleton of the lines, minus the silhouette edge (already in the thick outline).
    sk = skeleton(line_mask)
    sk[edge > 0] = 0
    inner_d = []
    pls = [pl for pl in polylines(sk) if len(pl) >= 4]
    pls = join_ends(pls, gap=line_px * 3.5)
    for pl in pls:
        if len(pl) < max(10, line_px * 3.5):
            continue
        short = len(pl) < line_px * 14  # letters, small details: smooth less
        pl = rdp(soften(pl, 3 if short else 7), 1.0 if short else 1.6)
        inner_d.append(smooth_d([(x * s, y * s) for x, y in pl]))
    sil_d = []
    for c in sil_c:
        c2 = soften([tuple(q) for q in c.reshape(-1, 2).tolist()], 9)
        a = cv2.approxPolyDP(np.array(c2, np.float32).reshape(-1, 1, 2), 1.8, True).reshape(-1, 2)
        sil_d.append(smooth_d([(x * s, y * s) for x, y in a.tolist()], closed=True))

    # Fills: each region closed by the lines takes its dominant color and is filled
    # entirely, up under the lines (like a fill when tattooing).
    barrier = cv2.dilate(cv2.bitwise_or(line_mask, edge // 255 * 0 + cv2.subtract(cv2.dilate(sil, np.ones((3, 3), np.uint8)), sil)),
                          np.ones((3, 3), np.uint8))
    free = cv2.bitwise_and(sil, cv2.bitwise_not(barrier))
    n, lab = cv2.connectedComponents(free, connectivity=4)
    under = int(max(2, line_px * .9))
    fills = {"red": np.zeros_like(sil), "shading": np.zeros_like(sil), "black": np.zeros_like(sil)}
    for i in range(1, n):
        reg = lab == i
        area = int(reg.sum())
        if area < 20:
            continue
        parts = {"red": (red_m[reg] > 0).mean(), "shading": (blue_m[reg] > 0).mean(),
                 "black": ((green_m[reg] > 0) | (thick[reg] > 0)).mean()}
        k, v = max(parts.items(), key=lambda kv: kv[1])
        if v >= .35:
            fills[k][reg] = 255
    zone = {}
    for k, m in fills.items():
        m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=under)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        if k == "black":
            m = cv2.bitwise_or(m, thick)
        elif k == "red":  # fallback: the red paints even if the lines do not close the zone
            m = cv2.bitwise_or(m, cv2.morphologyEx(red_m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)))
        zone[k] = zone_contours(cv2.bitwise_and(m, sil), s, 1.4)

    H = h * s
    g = []

    def layer(id_, kind, tech, needle, ink_, order, body):
        if body:
            g.append(f'  <g id="{id_}" data-buk-kind="{kind}" data-technique="{tech}" data-needle="{needle}" '
                     f'data-ink="{ink_}" data-order="{order}">\n' + "\n".join(body) + "\n  </g>")
    layer("red", "zone", "solid-red", "RM11", "red", 5,
          [f'    <path fill="{RED}" fill-rule="evenodd" d="{zone["red"]}"/>'] if zone["red"] else [])
    layer("shading", "zone", "whip", "RM9", "black", 3,
          [f'    <path fill="{BLACK}" fill-rule="evenodd" d="{zone["shading"]}"/>'] if zone["shading"] else [])
    layer("black", "zone", "solid-black", "RM13", "black", 4,
          [f'    <path fill="{BLACK}" fill-rule="evenodd" d="{zone["black"]}"/>'] if zone["black"] else [])
    style = 'fill="none" stroke="#111111" stroke-linecap="round" stroke-linejoin="round"'
    layer("inner", "line", "lining", "RL5", "black", 2,
          [f'    <path {style} stroke-width="{line_mm}" d="{d}"/>' for d in inner_d])
    layer("outline", "line", "bold-line", "RL11", "black", 1,
          [f'    <path {style} stroke-width="{outline_mm}" d="{d}"/>' for d in sil_d])
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width_mm:g}mm" height="{H:.1f}mm" '
            f'viewBox="0 0 {width_mm:g} {H:.1f}" data-buk-title="{title}"'
            + (f' data-buk-placement="{placement}"' if placement else "") + ">")
    return head + "\n" + "\n".join(g) + "\n</svg>\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("image")
    ap.add_argument("--crop", type=int, nargs=4, metavar=("X0", "Y0", "X1", "Y1"), help="crop box in source pixels")
    ap.add_argument("--width-mm", type=float, default=70, help="design width in mm")
    ap.add_argument("--title", default="Imported flash")
    ap.add_argument("--placement", default="", help="e.g. forearm, calf, chest")
    ap.add_argument("--line-mm", type=float, default=0.8, help="inner line stroke width in mm")
    ap.add_argument("--outline-mm", type=float, default=1.4, help="outline stroke width in mm")
    ap.add_argument("-o", "--out", help="output SVG (default: <image>.buk.svg)")
    a = ap.parse_args()
    img = cv2.imread(a.image)
    if img is None:
        sys.exit(f"Unreadable image: {a.image}")
    if a.crop:
        x0, y0, x1, y1 = a.crop
        img = img[y0:y1, x0:x1]
    svg = convert(img, a.width_mm, a.title, a.placement, a.line_mm, a.outline_mm)
    out = Path(a.out) if a.out else Path(a.image).with_suffix(".buk.svg")
    out.write_text(svg, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
