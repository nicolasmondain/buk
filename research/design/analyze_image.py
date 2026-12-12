#!/usr/bin/env python3
"""Objective measurements on a tattoo or flash image, to complement Claude's eye.

What the eye judges poorly, the script measures:
  - proportions of black / red / light (skin, paper) / other colors;
  - thickness of the black lines (median and 90th percentile, in % of the motif width);
  - center of gravity of the black (left/right, top/bottom balance);
  - readability as a thumbnail (does the motif reduced to 75 px keep its silhouette?).

Usage: python3 research/design/analyze_image.py image.jpg [--json]
Dependencies: pillow, numpy (opencv optional for line thickness).

The `measurements` key of the output is the front matter of a design note:
{black, red, light, other, line_median_pct}.
"""
from __future__ import annotations

import argparse
import json
import sys

try:
    import numpy as np
    from PIL import Image
except ImportError:  # pragma: no cover
    sys.exit("pip install pillow numpy")


def classify(rgb: "np.ndarray") -> dict[str, "np.ndarray"]:
    r, g, b = (rgb[..., i].astype(float) for i in range(3))
    mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / (mx + 1e-6)
    lum = .2126 * r + .7152 * g + .0722 * b
    red = (r > 90) & (r > g * 1.6) & (r > b * 1.4) & (sat > .45)
    black = (lum < 70) & ~red
    light = (~black) & (~red) & (lum > 150) & (sat < .45)
    other = ~(black | red | light)
    return {"black": black, "red": red, "light": light, "other": other}


def stroke_widths(black: "np.ndarray") -> tuple[float, float] | None:
    try:
        import cv2
    except ImportError:
        return None
    m = black.astype("uint8") * 255
    dist = cv2.distanceTransform(m, cv2.DIST_L2, 3)
    # Approximate skeleton: local maxima of the distance = half-thicknesses of the lines.
    dil = cv2.dilate(dist, np.ones((3, 3), np.uint8))
    ridge = (dist > 0) & (dist >= dil)
    w = 2 * dist[ridge]
    if w.size == 0:
        return None
    return float(np.median(w)), float(np.percentile(w, 90))


def analyze(path: str) -> dict:
    img = Image.open(path).convert("RGB")
    a = np.asarray(img)
    cls = classify(a)
    motif = ~cls["light"]
    ys, xs = np.nonzero(motif)
    if xs.size == 0:
        return {"file": path, "error": "no motif detected (image too light?)"}
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    bw = max(1, x1 - x0)
    crop = {k: v[y0:y1 + 1, x0:x1 + 1] for k, v in cls.items()}
    tot = crop["black"].size
    ratios = {k: round(100 * float(v.sum()) / tot, 1) for k, v in crop.items()}
    ny, nx = np.nonzero(crop["black"])
    cg = (round(float(nx.mean() / (x1 - x0 + 1)), 2), round(float(ny.mean() / (y1 - y0 + 1)), 2)) if nx.size else None
    sw = stroke_widths(crop["black"])
    small = img.crop((x0, y0, x1 + 1, y1 + 1)).resize((75, max(1, round(75 * (y1 - y0 + 1) / (x1 - x0 + 1)))))
    sm = ~classify(np.asarray(small))["light"]
    out = {
        "file": path,
        "size_px": [int(img.width), int(img.height)],
        "proportions_pct": ratios,
        "black_center_of_gravity": cg,
        "line_width_pct": {"median": round(float(100 * sw[0] / bw), 2), "p90": round(float(100 * sw[1] / bw), 2)} if sw else None,
        "thumbnail_fill_pct": round(100 * float(sm.mean()), 1),
    }
    # Ready to paste into the design note front matter (`measurements:`).
    out["measurements"] = {**ratios, "line_median_pct": out["line_width_pct"]["median"] if sw else None}
    notes = []
    if ratios["other"] > 8:
        notes.append("colors outside the buk palette (blue/green/yellow...): transpose to black/red")
    if cg and abs(cg[0] - .5) > .15:
        notes.append("black mass off-center horizontally: deliberately asymmetric composition?")
    if out["thumbnail_fill_pct"] > 85:
        notes.append("as a thumbnail the motif becomes a blob: silhouette not cut out enough")
    out["observations"] = notes
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("images", nargs="+")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    res = [analyze(p) for p in a.images]
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        for r in res:
            print(f"{r['file']}")
            for k, v in r.items():
                if k != "file":
                    print(f"  {k}: {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
