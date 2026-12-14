#!/usr/bin/env python3
"""Generate the color preview, the transfer stencils and the technical sheet of a buk flash.

Examples:
  python3 buk_stencil.py flash.svg --by needle
  python3 buk_stencil.py flash.svg --by technique --machine coil --mirror
  python3 buk_stencil.py flash.svg --by both --scale 1.2 --out stencils/
  python3 buk_stencil.py flash.svg --preview-only
  python3 buk_stencil.py --calibration --out calibration/   # test sheet, no flash needed

Outputs (in <flash>_stencils/ by default):
  preview.svg              color render on skin
  stencil-master.svg       the stencil to apply
  stencil-needle-*.svg     one stencil per needle + ink (--by needle|both)
  stencil-technique-*.svg  one stencil per shading type (--by technique|both)
  stencil-*.png            the same stencils, ready to print at real size (--png)
  sheet.html               printable A4 sheet, 1:1 scale, with settings and steps
  sequence.json            session run-through readable by the agent
  stencil-calibration.svg  (--calibration only) widths, gaps, dashes and codes to test your printer
"""
from __future__ import annotations

import argparse
import html
import json
import math
import sys
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

from buk_lib import (PALETTE, SVG_NS, Design, Layer, clone, element_direction, fmt, label_point,
                     load_data, load_design, poly_area, shape_polygons, tag)
from buk_validate import validate

TECH_ORDER = ["bold-line", "lining", "whip", "pepper", "solid-black", "solid-red", "highlight-white"]
PNG_DPI = 300
INK_FILL = {"black": PALETTE["black"], "red": PALETTE["red"], "white": PALETTE["white"]}

# Dotted lines of a stencil: (stroke width, dash array), in mm at scale 1. The calibration sheet
# prints these same patterns at several widths, so change them here only.
ZONE_DASH = ("0.25", "0.8 0.8")     # boundary of an area to shade or fill
GUIDE_DASH = ("0.25", "0.4 1.6")    # bold outline recalled on a per-needle / per-technique stencil
CONTEXT_DASH = ("0.2", "0.6 0.8")   # boundary of an unselected area, in grey on the sheet
CODE_SIZES = (1.6, 3.2)             # smallest and largest letter code, in mm
ARROW_WIDTH = "0.3"                 # whip / pepper direction arrow


def q(name: str) -> str:
    return f"{{{SVG_NS}}}{name}"


def new_svg(d: Design, scale: float = 1.0) -> ET.Element:
    vb = d.viewbox
    return ET.Element(q("svg"), {
        "width": f"{fmt(d.width_mm * scale)}mm", "height": f"{fmt(d.height_mm * scale)}mm",
        "viewBox": " ".join(fmt(v) for v in vb),
    })


def to_str(el: ET.Element) -> str:
    return ET.tostring(el, encoding="unicode")


def strip_meta(el: ET.Element) -> ET.Element:
    for e in el.iter():
        for k in [k for k in e.attrib if k.startswith("data-")]:
            del e.attrib[k]
    return el


# --------------------------------------------------------------------------- color preview

def preview_svg(d: Design, scale: float = 1.0) -> ET.Element:
    svg = new_svg(d, scale)
    defs = ET.SubElement(svg, q("defs"))
    pat = ET.SubElement(defs, q("pattern"), {"id": "pepper", "width": "1.2", "height": "1.2",
                                              "patternUnits": "userSpaceOnUse"})
    ET.SubElement(pat, q("circle"), {"cx": "0.3", "cy": "0.3", "r": "0.22", "fill": PALETTE["black"]})
    ET.SubElement(pat, q("circle"), {"cx": "0.9", "cy": "0.9", "r": "0.18", "fill": PALETTE["black"]})
    vb = d.viewbox
    ET.SubElement(svg, q("rect"), {"x": fmt(vb[0]), "y": fmt(vb[1]), "width": fmt(vb[2]),
                                   "height": fmt(vb[3]), "fill": PALETTE["skin"]})
    n = 0
    for L in d.layers:  # document order = stacking order
        g = ET.SubElement(svg, q("g"), {"id": f"preview-{L.id}"})
        for el in L.shapes:
            c = strip_meta(clone(el))
            if L.kind == "line":
                c.set("stroke", PALETTE["black"]); c.set("fill", "none")
            elif L.technique == "whip":
                n += 1
                gid = f"whip{n}"
                ang = element_direction(el, L)
                if ang is None:
                    gr = ET.SubElement(defs, q("radialGradient"), {"id": gid})
                    stops = [("0", "0.05"), ("0.6", "0.35"), ("1", "0.95")]
                else:
                    a = math.radians(ang)
                    gr = ET.SubElement(defs, q("linearGradient"), {
                        "id": gid, "x1": fmt(0.5 - 0.5 * math.cos(a)), "y1": fmt(0.5 - 0.5 * math.sin(a)),
                        "x2": fmt(0.5 + 0.5 * math.cos(a)), "y2": fmt(0.5 + 0.5 * math.sin(a))})
                    stops = [("0", "1"), ("0.35", "0.7"), ("1", "0")]
                for off, op in stops:
                    ET.SubElement(gr, q("stop"), {"offset": off, "stop-color": PALETTE["black"], "stop-opacity": op})
                c.set("fill", f"url(#{gid})"); c.set("stroke", "none")
            elif L.technique == "pepper":
                c.set("fill", "url(#pepper)"); c.set("stroke", "none")
            else:
                c.set("fill", INK_FILL.get(L.ink, PALETTE["black"])); c.set("stroke", "none")
            g.append(c)
    return svg


# --------------------------------------------------------------------------- stencils

def _zone_marks(parent: ET.Element, el: ET.Element, L: Layer, code: str, color: str):
    polys, _ = shape_polygons(el)
    if not polys:
        return
    x, y, margin = el.get("data-label-x"), el.get("data-label-y"), None
    if x is not None and y is not None:
        x, y = float(x), float(y)
        margin = 2.0
    else:
        x, y, margin = label_point(polys)
    area = sum(poly_area(p) for p in polys)
    size = max(CODE_SIZES[0], min(CODE_SIZES[1], 1.6 * max(margin, 0.5), math.sqrt(max(area, 0.1)) * 0.9))
    if code and area >= 6.0:
        t = ET.SubElement(parent, q("text"), {
            "x": fmt(x), "y": fmt(y + size * 0.36), "font-size": fmt(size), "text-anchor": "middle",
            "font-family": "Arial, Helvetica, sans-serif", "font-weight": "700", "fill": color})
        t.text = code
    ang = element_direction(el, L)
    if ang is not None and L.technique in ("whip", "pepper"):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        length = max(2.5, min(6.0, margin * 1.6 if margin else 4))
        sx, sy = x - ux * length / 2, y - uy * length / 2
        if code and area >= 6.0:  # the arrow goes beside the letter
            sx, sy = sx - uy * size * 0.9, sy + ux * size * 0.9
        ex, ey = sx + ux * length, sy + uy * length
        ET.SubElement(parent, q("line"), {"x1": fmt(sx), "y1": fmt(sy), "x2": fmt(ex), "y2": fmt(ey),
                                          "stroke": color, "stroke-width": ARROW_WIDTH, "stroke-linecap": "round"})
        hx, hy = ex - ux * 1.0, ey - uy * 1.0
        ET.SubElement(parent, q("polygon"), {
            "points": f"{fmt(ex)},{fmt(ey)} {fmt(hx - uy * 0.55)},{fmt(hy + ux * 0.55)} {fmt(hx + uy * 0.55)},{fmt(hy - ux * 0.55)}",
            "fill": color})


def stencil_svg(d: Design, selected: list[Layer], techniques: dict, *, context: str = "none",
                mirror: bool = False, scale: float = 1.0) -> ET.Element:
    """context: none | faint (unselected lines in light grey) | dotted (bold-line outline dotted)."""
    svg = new_svg(d, scale)
    vb = d.viewbox
    ET.SubElement(svg, q("rect"), {"x": fmt(vb[0]), "y": fmt(vb[1]), "width": fmt(vb[2]),
                                   "height": fmt(vb[3]), "fill": "#FFFFFF"})
    root = ET.SubElement(svg, q("g"))
    if mirror:
        root.set("transform", f"translate({fmt(2 * vb[0] + vb[2])},0) scale(-1,1)")
    sel_ids = {L.id for L in selected}
    others = [L for L in d.layers if L.id not in sel_ids]
    if context == "faint":
        g = ET.SubElement(root, q("g"), {"id": "context"})
        for L in others:
            for el in L.shapes:
                c = strip_meta(clone(el))
                c.set("fill", "none"); c.set("stroke", "#C9C9C9")
                c.set("stroke-width", "0.35" if L.kind == "line" else CONTEXT_DASH[0])
                if L.kind == "zone":
                    c.set("stroke-dasharray", CONTEXT_DASH[1])
                g.append(c)
    elif context == "dotted":
        g = ET.SubElement(root, q("g"), {"id": "guides"})
        for L in others:
            if L.technique != "bold-line":
                continue
            for el in L.shapes:
                c = strip_meta(clone(el))
                c.set("fill", "none"); c.set("stroke", "#000000"); c.set("stroke-width", GUIDE_DASH[0])
                c.set("stroke-dasharray", GUIDE_DASH[1])
                g.append(c)
    for L in sorted(selected, key=lambda l: (l.kind != "zone", l.order)):
        g = ET.SubElement(root, q("g"), {"id": f"stencil-{L.id}"})
        code = techniques.get(L.technique, {}).get("code", "")
        for el in L.shapes:
            c = strip_meta(clone(el))
            if L.kind == "line":
                c.set("fill", "none"); c.set("stroke", "#000000")
                g.append(c)
            else:
                c.set("fill", "none"); c.set("stroke", "#000000"); c.set("stroke-width", ZONE_DASH[0])
                c.set("stroke-dasharray", ZONE_DASH[1])
                g.append(c)
                _zone_marks(g, el, L, code, "#000000")
    return svg


def groups(d: Design, by: str) -> list[tuple[str, str, list[Layer]]]:
    """Return [(file key, title, layers)] sorted by session order."""
    buckets: dict[str, list[Layer]] = {}
    for L in d.layers:
        key = f"{L.needle}-{L.ink}" if by == "needle" else L.technique
        buckets.setdefault(key, []).append(L)
    out = []
    for key, layers in buckets.items():
        title = (f"{layers[0].needle} · {layers[0].ink} ink" if by == "needle" else key)
        out.append((key, title, layers))
    out.sort(key=lambda t: min(l.order for l in t[2]))
    return out


# --------------------------------------------------------------------------- HTML sheet

CSS = """
:root{--ink:#111;--red:#C1121F;--paper:#FBF6EC;--line:#d9cfbf;--muted:#6b6257}
*{box-sizing:border-box}
body{margin:0;background:#e9e2d4;color:var(--ink);font:13px/1.45 "Helvetica Neue",Arial,sans-serif}
.page{width:210mm;min-height:297mm;margin:12px auto;padding:12mm;background:var(--paper);
  box-shadow:0 2px 12px rgba(0,0,0,.15);position:relative}
h1,h2{font-family:Impact,"Arial Black","Helvetica Neue",sans-serif;letter-spacing:.04em;
  text-transform:uppercase;margin:0}
h1{font-size:30px}h2{font-size:20px;margin-bottom:2mm}
.rule{height:3px;background:var(--red);margin:3mm 0 4mm;box-shadow:0 3px 0 var(--ink)}
.meta{color:var(--muted);font-size:12px}
.row{display:flex;gap:8mm;align-items:flex-start}
.col{flex:1;min-width:0}
table{border-collapse:collapse;width:100%;font-size:11.5px}
th,td{border-bottom:1px solid var(--line);padding:1.6mm 1.4mm;text-align:left;vertical-align:top}
th{font-size:10px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted)}
.badge{display:inline-block;padding:0 1.8mm;border:1px solid currentColor;border-radius:2mm;
  font-size:10px;text-transform:uppercase;letter-spacing:.05em}
.seed{color:#9a6b00}.sourced{color:#1d6b34}
.ink{display:inline-block;width:3mm;height:3mm;border:1px solid #111;vertical-align:-0.4mm;margin-right:1mm}
.stencil{background:#fff;border:1px dashed #b9ae9c;display:inline-block;line-height:0}
.preview{max-width:100%;height:auto}
.preview svg{max-width:68mm;max-height:105mm;width:auto;height:auto}
ul{margin:1mm 0 2mm 4.5mm;padding:0}li{margin:.4mm 0}
.mat{font-size:11.5px;list-style:none;margin-left:0}
.k{color:var(--muted);font-size:10px;text-transform:uppercase;letter-spacing:.06em;margin-top:2.4mm}
.ruler{margin-top:4mm}
.note{font-size:11px;color:var(--muted)}
.warn{color:var(--red);font-weight:600}
.step{font-family:Impact,"Arial Black",sans-serif;color:var(--red);font-size:26px;line-height:1;margin-right:3mm}
@media print{body{background:#fff}.page{margin:0;box-shadow:none;background:#fff;min-height:0;page-break-after:always}
  @page{size:A4;margin:0}}
"""

INK_SWATCH = {"black": PALETTE["black"], "red": PALETTE["red"], "white": PALETTE["white"]}


def esc(s) -> str:
    return html.escape(str(s))


def ruler_svg() -> str:
    ticks = "".join(
        f'<line x1="{i}" y1="0" x2="{i}" y2="{4 if i % 10 == 0 else 2}" stroke="#111" stroke-width="0.2"/>'
        for i in range(0, 51))
    return (f'<svg width="52mm" height="8mm" viewBox="-1 -0.5 52 8">{ticks}'
            f'<line x1="0" y1="0" x2="50" y2="0" stroke="#111" stroke-width="0.3"/>'
            f'<text x="25" y="7.2" font-size="2.6" text-anchor="middle" font-family="Arial">50 mm, check after printing</text></svg>')


def tech_block(layers: list[Layer], tech: dict, needles: dict, machine: str) -> str:
    L = layers[0]
    status = tech.get("status", "seed")
    badge = (f'<span class="badge sourced">sourced ({len(tech.get("sources", []))})</span>' if status == "sourced"
             else '<span class="badge seed">seed · to adjust</span>')
    volts = tech.get("voltage", {})
    vtxt = " · ".join(f"{'<b>' if k == machine else ''}{k} {v}{'' if 'V' in v else ' V'}{'</b>' if k == machine else ''}"
                      for k, v in volts.items())
    steps = "".join(f"<li>{esc(g)}</li>" for g in tech.get("steps", []))
    errs = "".join(f"<li>{esc(g)}</li>" for g in tech.get("mistakes", []))
    rows = "".join(
        f"<tr><td>{esc(l.id)}</td><td><b>{esc(l.needle)}</b> — {esc(needles.get(l.needle, {}).get('name', ''))}"
        f" · 0.35 mm · {esc(needles.get(l.needle, {}).get('taper', ''))}</td>"
        f"<td><span class='ink' style='background:{INK_SWATCH.get(l.ink, '#111')}'></span>{esc(l.ink)}</td>"
        f"<td>{l.order}</td></tr>" for l in layers)
    return f"""
<div class="tech">
  <h2>{esc(tech.get('name', L.technique))} {badge}</h2>
  <table>
    <tr><th>Layer</th><th>Needle</th><th>Ink</th><th>Order</th></tr>
    {rows}
  </table>
  <div class="k">Settings (starting point)</div>
  <div>Voltage: {vtxt}<br>Stroke: {esc(tech.get('stroke_mm', '—'))} mm · Angle: {esc(tech.get('angle', '—'))}<br>
  Hand: {esc(tech.get('hand_speed', '—'))}{('<br>Needle hang: ' + esc(tech['needle_hang'])) if tech.get('needle_hang') else ''}{('<br>Depth: ' + esc(tech['depth'])) if tech.get('depth') else ''}</div>
  <div class="k">Steps</div><ul>{steps}</ul>
  <div class="k">Success</div><div>{esc(tech.get('success', ''))}</div>
  <div class="k">If it goes wrong</div><ul>{errs}</ul>
</div>"""


def sheet_html(d: Design, report: dict, preview: str, master: str, sheets: list[dict],
               techniques: dict, needles: dict, machine: str, mirror: bool, scale: float) -> str:
    layers = sorted(d.layers, key=lambda l: l.order)
    rows = "".join(
        f"<tr><td><b>{L.order}</b></td><td>{esc(techniques.get(L.technique, {}).get('name', L.technique))}"
        f"<div class='note'>{esc(L.id)}</div></td><td><b>{esc(L.needle)}</b></td>"
        f"<td><span class='ink' style='background:{INK_SWATCH.get(L.ink, '#111')}'></span>{esc(L.ink)}</td>"
        f"<td>{esc(techniques.get(L.technique, {}).get('voltage', {}).get(machine, '—').split(' (')[0].replace(' V', ''))} V</td></tr>"
        for L in layers)
    carts: dict[str, list[str]] = {}
    for L in layers:
        carts.setdefault(f"{L.needle} ({L.ink})", []).append(L.id)
    cart_li = "".join(f"<li>☐ Cartridge <b>{esc(k)}</b> — {esc(', '.join(v))}</li>" for k, v in carts.items())
    inks = sorted({L.ink for L in layers}, key=["black", "red", "white"].index)
    ink_li = "".join(f"<li>☐ {esc(i).capitalize()} ink (REACH compliant, batch number noted)</li>" for i in inks)
    warn = ""
    if d.width_mm * scale > 186 or d.height_mm * scale > 273:
        warn = "<p class='warn'>The design exceeds the A4 printable area: print the stencils on A3 (100 % scale).</p>"
    if any(L.ink == "red" for L in layers):
        warn += "<p class='warn'>Red present: patch test recommended (the most allergenic pigment).</p>"
    val = "".join(f"<li>{esc(w)}</li>" for w in report["warnings"]) or "<li>Nothing to report.</li>"
    ratios = report["info"]["ratios_pct"]

    pages = [f"""
<section class="page">
  <h1>{esc(d.title)}</h1>
  <div class="meta">buk · session sheet · {date.today().isoformat()} · {fmt(d.width_mm * scale)} × {fmt(d.height_mm * scale)} mm
   {('· ' + esc(d.placement)) if d.placement else ''} · machine: {esc(machine)} {'· MIRRORED stencils' if mirror else ''}</div>
  <div class="rule"></div>
  <div class="row">
    <div class="col" style="flex:0 0 68mm"><div class="preview">{preview}</div>
      <div class="note">Visible surfaces ≈ black {ratios['black']} % · shading {ratios['shading']} % · red {ratios['red']} % · white {ratios['white']} % · skin {ratios['skin']} %</div>
    </div>
    <div class="col">
      <h2>Run-through</h2>
      <table><tr><th>#</th><th>Step</th><th>Needle</th><th>Ink</th><th>{esc(machine)}</th></tr>{rows}</table>
      <div class="k">Supplies</div>
      <ul class="mat">{cart_li}{ink_li}
        <li>☐ Transfer paper + stencil application solution · disposable razor · antiseptic</li>
        <li>☐ Nitrile gloves · barrier film · ink caps · petroleum jelly · tongue depressors · paper towels</li>
        <li>☐ Green soap/cleaning solution · rinse cup · sharps container (DASRI in France) · dressing</li></ul>
      {warn}
    </div>
  </div>
  <div class="k">Design check</div><ul>{val}</ul>
  <div class="k">Stencil key</div>
  <div class="note">Solid line = to tattoo · tight dotted line = zone boundary (do not line) ·
   wide dotted line = outline guide · W whip · P pepper · K solid black · R red · H white highlight · arrow = whip direction.
   "seed" values are starting points: dial them in on synthetic skin before real skin.</div>
  <div class="ruler">{ruler_svg()}</div>
</section>
<section class="page">
  <h1>Master stencil</h1><div class="meta">To apply on the skin · 1:1 scale · print at 100 %</div>
  <div class="rule"></div>
  <div class="stencil">{master}</div>
  <div class="ruler">{ruler_svg()}</div>
</section>"""]
    for sh in sheets:
        by_tech: dict[str, list[Layer]] = {}
        for L in sh["layers"]:
            by_tech.setdefault(L.technique, []).append(L)
        blocks = "".join(tech_block(ls, techniques.get(t, {}), needles, machine) for t, ls in by_tech.items())
        pages.append(f"""
<section class="page">
  <div class="row" style="align-items:center"><span class="step">{sh['step']}</span>
    <div><h1>{esc(sh['title'])}</h1><div class="meta">{esc(sh['kind_label'])} · file {esc(sh['file'])}</div></div></div>
  <div class="rule"></div>
  <div class="row">
    <div class="col" style="flex:0 0 auto"><div class="stencil">{sh['svg_faint']}</div>
      <div class="note">Grey = rest of the design, for orientation.</div></div>
    <div class="col">{blocks}</div>
  </div>
</section>""")
    return (f"<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{esc(d.title)} — stencils</title><style>{CSS}</style></head><body>{''.join(pages)}</body></html>")


# --------------------------------------------------------------------------- calibration sheet

CAL_SIZE = (180.0, 140.0)  # mm
CAL_WIDTHS = (0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6, 0.8, 1.0)
CAL_GAPS = (0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0)
CAL_DASH_WIDTHS = (0.2, 0.25, 0.3, 0.4, 0.5)
CAL_DIAMETERS = (1.0, 1.5, 2.0, 3.0, 4.0, 5.0)
CAL_PAIR_WIDTHS = (0.35, 0.8)  # a fine line and a bold outline


def calibration_svg(mirror: bool = False) -> ET.Element:
    """Test sheet to print and transfer: it shows what YOUR printer and paper reproduce.

    No source gives the thinnest line or the smallest gap a stencil keeps (research/notes/web-*):
    the values read on this sheet are measurements of one setup, not sourced values.
    """
    w, h = CAL_SIZE
    svg = ET.Element(q("svg"), {"width": f"{fmt(w)}mm", "height": f"{fmt(h)}mm", "viewBox": f"0 0 {fmt(w)} {fmt(h)}"})
    ET.SubElement(svg, q("rect"), {"x": "0", "y": "0", "width": fmt(w), "height": fmt(h), "fill": "#FFFFFF"})
    root = ET.SubElement(svg, q("g"), {"stroke": "#000000", "fill": "none"})
    if mirror:
        root.set("transform", f"translate({fmt(w)},0) scale(-1,1)")

    def text(x, y, s, size=2.2, anchor="start", weight="400"):
        t = ET.SubElement(root, q("text"), {
            "x": fmt(x), "y": fmt(y), "font-size": fmt(size), "text-anchor": anchor, "font-weight": weight,
            "font-family": "Arial, Helvetica, sans-serif", "fill": "#000000", "stroke": "none"})
        t.text = s

    def line(x1, y1, x2, y2, width, dash=None):
        el = ET.SubElement(root, q("line"), {"x1": fmt(x1), "y1": fmt(y1), "x2": fmt(x2), "y2": fmt(y2),
                                             "stroke-width": fmt(width)})
        if dash:
            el.set("stroke-dasharray", dash)

    text(5, 7, "buk stencil calibration: print at 100%, transfer, note what stays clean", 3, weight="700")
    for i in range(0, 51):  # same 50 mm check ruler as the sheet
        line(5 + i, 11, 5 + i, 15 if i % 10 == 0 else 13, 0.2)
    line(5, 11, 55, 11, 0.3)
    text(58, 14, "50 mm")

    text(5, 24, "A  line width (mm), along and across the paper feed", weight="700")
    for i, lw in enumerate(CAL_WIDTHS):
        y = 30 + i * 4
        text(5, y + 0.8, fmt(lw))
        line(14, y, 44, y, lw)
        x = 54 + i * 5
        line(x, 28, x, 60, lw)
        text(x, 64.5, fmt(lw), 2, "middle")

    text(108, 24, "B  gap between two lines (mm)", weight="700")
    for row, lw in enumerate(CAL_PAIR_WIDTHS):
        y = 28 + row * 20
        for i, gap in enumerate(CAL_GAPS):
            x = 110 + i * 8.5
            line(x, y, x, y + 12, lw)
            line(x + lw + gap, y, x + lw + gap, y + 12, lw)
            text(x + (lw + gap) / 2, y + 15.5, fmt(gap), 2, "middle")
        text(110, y + 18.6, f"lines of {fmt(lw)} mm", 1.8)

    text(5, 76, "C  dotted boundaries: line width (mm) by dash pattern", weight="700")
    patterns = (("area", ZONE_DASH), ("outline guide", GUIDE_DASH), ("context", CONTEXT_DASH))
    for col, (name, (current, dash)) in enumerate(patterns):
        x = 16 + col * 43
        text(x, 81, f"{name}: dash {dash}, today {current}", 1.8)
        for i, lw in enumerate(CAL_DASH_WIDTHS):
            line(x, 85 + i * 4.5, x + 38, 85 + i * 4.5, lw, dash)
    for i, lw in enumerate(CAL_DASH_WIDTHS):
        text(5, 85.8 + i * 4.5, fmt(lw))

    text(148, 76, "D  codes and arrow", weight="700")
    lo, hi = CODE_SIZES
    for i, size in enumerate((lo, lo + (hi - lo) / 3, lo + 2 * (hi - lo) / 3, hi)):
        y = 83 + i * 5.5
        text(148, y, fmt(size), 1.8)
        text(155, y, "W P K R H", size, weight="700")
    line(155, 105, 161, 105, float(ARROW_WIDTH))
    ET.SubElement(root, q("polygon"), {"points": "161,105 160,104.45 160,105.55", "fill": "#000000", "stroke": "none"})

    text(5, 114, "E  closed shapes: inner diameter (mm)", weight="700")
    for row, lw in enumerate(CAL_PAIR_WIDTHS):
        cy = 121 + row * 9
        for i, dia in enumerate(CAL_DIAMETERS):
            ET.SubElement(root, q("circle"), {"cx": fmt(12 + i * 12), "cy": fmt(cy), "r": fmt(dia / 2 + lw / 2),
                                              "stroke-width": fmt(lw)})
        text(12 + len(CAL_DIAMETERS) * 12, cy + 0.8, f"lines of {fmt(lw)} mm", 1.8)
    for i, dia in enumerate(CAL_DIAMETERS):
        text(12 + i * 12, 137, fmt(dia), 2, "middle")
    return svg


# --------------------------------------------------------------------------- main

def slug(s: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in s.lower()).strip("-")


def write_svg(path: Path, el: ET.Element):
    path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n' + to_str(el), encoding="utf-8")


def write_png(path: Path, el: ET.Element):
    """PNG at PNG_DPI, tagged with its resolution: prints at the size of the SVG. Black on white:
    the white comes from the stencil's own background rect."""
    from buk_render import render, set_dpi  # local import: buk_render imports this module
    width_mm = float(el.get("width").removesuffix("mm"))
    render(to_str(el), path, round(width_mm / 25.4 * PNG_DPI))
    set_dpi(path, PNG_DPI)


def run(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg", nargs="?", help="flash following the buk contract")
    ap.add_argument("--by", choices=["needle", "technique", "both"], default="both",
                    help="how to split the stencils: per needle, per shading technique, or both")
    ap.add_argument("--out", help="output folder (default: <flash>_stencils)")
    ap.add_argument("--mirror", action="store_true", help="mirrored stencils (inkjet paper, see STENCILS.md)")
    ap.add_argument("--scale", type=float, default=1.0, help="print scale factor (1.0 = design size)")
    ap.add_argument("--machine", choices=["pen", "rotary", "coil"], default="pen", help="machine type for the voltages")
    ap.add_argument("--png", action="store_true",
                    help=f"also write each stencil as a PNG ({PNG_DPI} dpi, real size) to print directly")
    ap.add_argument("--preview-only", action="store_true", help="write preview.svg only")
    ap.add_argument("--force", action="store_true", help="generate despite validation errors")
    ap.add_argument("--calibration", action="store_true",
                    help="write stencil-calibration.svg only: a test sheet for your printer and paper (no flash needed)")
    a = ap.parse_args(argv)
    if a.calibration and (a.svg or a.scale != 1.0):
        ap.error("--calibration takes no flash and no --scale: the sheet is printed 1:1")

    if a.calibration:
        if a.png:
            import buk_render  # local import: buk_render imports this module
            if buk_render.engine() is None:
                print(buk_render.NO_ENGINE, file=sys.stderr)
                return 1
        out = Path(a.out) if a.out else Path(".")
        out.mkdir(parents=True, exist_ok=True)
        sheet = calibration_svg(a.mirror)
        write_svg(out / "stencil-calibration.svg", sheet)
        print(out / "stencil-calibration.svg")
        if a.png:
            write_png(out / "stencil-calibration.png", sheet)
            print(out / "stencil-calibration.png")
        return 0
    if not a.svg:
        ap.error("a flash is required (or --calibration)")

    report = validate(a.svg)
    if report["errors"] and not a.force:
        print("The flash does not follow the buk contract:", file=sys.stderr)
        for e in report["errors"]:
            print(f"  - {e}", file=sys.stderr)
        print("Fix the SVG (or use --force).", file=sys.stderr)
        return 1
    if a.png:
        import buk_render  # local import: buk_render imports this module
        if buk_render.engine() is None:
            print(buk_render.NO_ENGINE, file=sys.stderr)
            return 1

    d = load_design(a.svg)
    techniques, needles = load_data()
    out = Path(a.out) if a.out else d.path.with_name(d.path.stem + "_stencils")
    out.mkdir(parents=True, exist_ok=True)

    prev = preview_svg(d, a.scale)
    write_svg(out / "preview.svg", prev)
    if a.preview_only:
        print(out / "preview.svg")
        return 0

    master = stencil_svg(d, d.layers, techniques, mirror=a.mirror, scale=a.scale)
    write_svg(out / "stencil-master.svg", master)
    if a.png:
        write_png(out / "stencil-master.png", master)

    modes = ["needle", "technique"] if a.by == "both" else [a.by]
    sheets = []
    for mode in modes:
        for i, (key, title, layers) in enumerate(groups(d, mode), 1):
            prefix = "needle" if mode == "needle" else "technique"
            fname = f"stencil-{prefix}-{slug(key)}.svg"
            stencil = stencil_svg(d, layers, techniques, context="dotted", mirror=a.mirror, scale=a.scale)
            write_svg(out / fname, stencil)
            if a.png:
                write_png((out / fname).with_suffix(".png"), stencil)
            faint = stencil_svg(d, layers, techniques, context="faint", mirror=a.mirror, scale=a.scale)
            if mode == "technique":
                title = techniques.get(key, {}).get("name", key)
            sheets.append({"step": min(l.order for l in layers), "title": title, "file": fname,
                           "kind_label": "stencil per needle" if mode == "needle" else "stencil per technique",
                           "layers": sorted(layers, key=lambda l: l.order), "svg_faint": to_str(faint)})

    (out / "sheet.html").write_text(
        sheet_html(d, report, to_str(preview_svg(d, 1.0)), to_str(master), sheets, techniques, needles,
                   a.machine, a.mirror, a.scale), encoding="utf-8")

    seq = [{
        "order": L.order, "layer": L.id, "technique": L.technique,
        "technique_name": techniques.get(L.technique, {}).get("name"), "needle": L.needle, "ink": L.ink,
        "voltage": techniques.get(L.technique, {}).get("voltage", {}).get(a.machine),
        "status": techniques.get(L.technique, {}).get("status"),
        "stencil_needle": f"stencil-needle-{slug(L.needle + '-' + L.ink)}.svg" if "needle" in modes else None,
        "stencil_technique": f"stencil-technique-{slug(L.technique)}.svg" if "technique" in modes else None,
    } for L in sorted(d.layers, key=lambda l: l.order)]
    (out / "sequence.json").write_text(json.dumps({
        "title": d.title, "size_mm": [d.width_mm * a.scale, d.height_mm * a.scale], "machine": a.machine,
        "mirror": a.mirror, "warnings": report["warnings"], "steps": seq}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    print(f"Stencils written to {out}/")
    for p in sorted(out.iterdir()):
        print(f"  {p.name}")
    for w in report["warnings"]:
        print(f"  WARNING  {w}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
