#!/usr/bin/env python3
"""Check that a flash follows the buk SVG contract and the old school rules.

Usage: python3 buk_validate.py design.svg [--json]
Exit code: 0 if there are no errors (warnings do not block), 1 otherwise.
"""
from __future__ import annotations

import argparse
import json
import sys

from buk_lib import (INKS, PALETTE, coverage, load_data, load_design, poly_area, shape_polygons, tag)

ALLOWED_COLORS = {c.lower() for c in PALETTE.values()} | {"none", "black", "white", "#000", "#000000", "#fff"}
INK_BY_TECH = {
    "bold-line": "black", "lining": "black", "whip": "black", "pepper": "black",
    "solid-black": "black", "solid-red": "red", "highlight-white": "white",
}
EMPTY_RATIOS = {"black": 0, "shading": 0, "red": 0, "white": 0, "skin": 0}


def validate(path: str) -> dict:
    techniques, needles = load_data()
    errors: list[str] = []
    warns: list[str] = []
    info: dict = {}
    d = load_design(path)
    root = d.root

    if not (root.get("width", "").endswith("mm") and root.get("height", "").endswith("mm")):
        errors.append("<svg> width/height must be in mm (e.g. width=\"80mm\").")
    if d.viewbox[2] <= 0 or d.viewbox[3] <= 0:
        errors.append("viewBox missing or invalid.")
    elif abs(d.viewbox[2] - d.width_mm) > 0.01 or abs(d.viewbox[3] - d.height_mm) > 0.01:
        errors.append("viewBox must be 0 0 <width_mm> <height_mm> (1 unit = 1 mm).")
    if not d.layers:
        errors.append("No <g data-buk-kind=…> layer found at the top level.")

    for el in root.iter():
        if tag(el) in ("image", "text", "foreignObject"):
            errors.append(f"<{tag(el)}> not allowed: draw with paths (lettering included).")

    for L in d.layers:
        where = f"layer \"{L.id}\""
        if L.kind not in ("line", "zone"):
            errors.append(f"{where}: data-buk-kind must be line or zone.")
        tech = techniques.get(L.technique)
        if not tech:
            errors.append(f"{where}: unknown data-technique \"{L.technique}\" ({', '.join(techniques)}).")
        elif tech["kind"] != L.kind:
            errors.append(f"{where}: technique {L.technique} expects data-buk-kind={tech['kind']}.")
        nd = needles.get(L.needle)
        if not nd:
            errors.append(f"{where}: needle \"{L.needle}\" missing from assets/needles.json.")
        if L.ink not in INKS:
            errors.append(f"{where}: data-ink \"{L.ink}\" refused: black, red or white only (buk palette).")
        elif L.technique in INK_BY_TECH and INK_BY_TECH[L.technique] != L.ink:
            errors.append(f"{where}: {L.technique} is done in {INK_BY_TECH[L.technique]}, not in {L.ink}.")
        if L.order < 1:
            errors.append(f"{where}: data-order must be an integer >= 1.")
        if L.el.get("transform"):
            errors.append(f"{where}: no transform on a layer <g>.")
        if nd and L.kind == "line" and nd.get("family") != "liner":
            warns.append(f"{where}: line done with {L.needle} ({nd['family']}), a round liner is expected.")
        if nd and tech and tech.get("recommended_needles") and L.needle not in tech["recommended_needles"]:
            warns.append(f"{where}: {L.needle} unusual for {L.technique} "
                         f"(recommended: {', '.join(tech['recommended_needles'])}).")
        shapes = L.shapes
        if not shapes:
            warns.append(f"{where}: empty layer.")
        for el in shapes:
            for attr in ("fill", "stroke"):
                v = (el.get(attr) or "").lower()
                if v and v not in ALLOWED_COLORS and not v.startswith("url("):
                    errors.append(f"{where}: color {attr}={v} outside the palette "
                                  "(black #111111, red #C1121F, white #FFFFFF).")
            polys, closed = shape_polygons(el)
            if L.kind == "line":
                if not el.get("stroke") or el.get("stroke") == "none":
                    errors.append(f"{where}: a line must have a stroke.")
                sw = el.get("stroke-width")
                if nd and sw and "stroke_mm" in nd and abs(float(sw) - nd["stroke_mm"]) > 0.35:
                    warns.append(f"{where}: stroke-width {sw} mm far from the {nd['stroke_mm']} mm "
                                 f"expected for {L.needle}.")
            else:
                if not closed:
                    errors.append(f"{where}: zone <{tag(el)}> not closed (end the path with Z).")
                area = sum(poly_area(p) for p in polys)
                if area < 1.0 and L.technique != "highlight-white":
                    warns.append(f"{where}: {area:.1f} mm² zone is too small to fill; make it a line?")

    # Visible proportions (sampling: the top zone wins).
    sil = [L for L in d.layers if L.technique == "bold-line"]
    ratios = coverage(d) if not errors else dict(EMPTY_RATIOS)
    info["ratios_pct"] = ratios
    if not errors:
        # Benchmarks drawn from real flash sheets (70 % red rose, line only): these are tips.
        if ratios["black"] + ratios["shading"] < 3 and ratios["red"] > 40:
            warns.append("Tip: a little black whip at the base of the shapes (under the petals, in the folds) "
                         "would add volume and help the red age well.")
        if ratios["red"] > 85:
            warns.append(f"Red ≈ {ratios['red']} %: almost everything is red, keep some skin breaks.")
        if ratios["white"] > 5:
            warns.append(f"White ≈ {ratios['white']} %: white is limited to small highlights.")
    if not sil:
        warns.append("No bold-line layer: the thick outer outline is the signature of the style.")
    configs = sorted({(L.needle, L.ink) for L in d.layers})
    info["configurations"] = [f"{n} / {i}" for n, i in configs]
    if len(configs) > 7:
        warns.append(f"{len(configs)} needle/ink configurations: simplify (3 to 6 for a flash).")
    info["size_mm"] = [d.width_mm, d.height_mm]
    return {"file": str(path), "errors": errors, "warnings": warns, "info": info}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("--json", action="store_true", help="JSON output")
    a = ap.parse_args()
    r = validate(a.svg)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"buk validate — {r['file']}")
        print(f"  size: {r['info']['size_mm'][0]} × {r['info']['size_mm'][1]} mm")
        print(f"  configurations: {', '.join(r['info']['configurations'])}")
        print("  visible surfaces (≈ %): " + ", ".join(f"{k} {v}" for k, v in r["info"]["ratios_pct"].items()))
        for e in r["errors"]:
            print(f"  ERROR  {e}")
        for w in r["warnings"]:
            print(f"  WARNING  {w}")
        print("  OK" if not r["errors"] else f"  {len(r['errors'])} error(s)")
    return 1 if r["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
