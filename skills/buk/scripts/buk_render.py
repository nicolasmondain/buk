#!/usr/bin/env python3
"""buk's eyes: render a flash as images so Claude can look at it and critique it.

Writes, in <flash>_render/:
  preview.png     the color flash on skin (comfortable on-screen size)
  thumbnail.png   the flash shrunk to ~2 cm wide: silhouette readability test
  values.png      high-contrast greyscale: three-value test (black / shadow / light)
  plate.png       the 4 construction steps (silhouette, lines, black, color)

Render engine, in order: rsvg-convert (brew install librsvg), cairosvg (pip), headless Chrome /
Chromium. Usage: python3 buk_render.py flash.svg [--out folder]
"""
from __future__ import annotations

import argparse
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

from buk_plate import plate
from buk_stencil import preview_svg, to_str
from buk_lib import load_design

CHROMES = ["google-chrome", "chromium", "chromium-browser",
           "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
           "/Applications/Chromium.app/Contents/MacOS/Chromium"]


NO_ENGINE = "No render engine: brew install librsvg  (or pip install cairosvg)"


def engine() -> str | None:
    """The first available render engine: "rsvg-convert", "cairosvg", the Chrome path, or None."""
    if shutil.which("rsvg-convert"):
        return "rsvg-convert"
    try:
        import cairosvg  # noqa: F401
        return "cairosvg"
    except ImportError:
        pass
    for c in CHROMES:
        exe = shutil.which(c) or (c if Path(c).exists() else None)
        if exe:
            return exe
    return None


def render(svg_text: str, png: Path, width_px: int, background: str | None = None) -> None:
    """Write `svg_text` as a PNG `width_px` wide; `background` is a CSS color (default: transparent)."""
    exe = engine()
    if exe is None:
        sys.exit(NO_ENGINE)
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as fh:
        fh.write(svg_text)
        src = fh.name
    if exe == "rsvg-convert":
        bg = ["-b", background] if background else []
        subprocess.run(["rsvg-convert", "-w", str(width_px), *bg, src, "-o", str(png)], check=True)
    elif exe == "cairosvg":
        import cairosvg
        cairosvg.svg2png(url=src, write_to=str(png), output_width=width_px, background_color=background)
    else:
        html = Path(src).with_suffix(".html")
        html.write_text(f"<html><body style='margin:0;background:{background or 'transparent'}'>"
                        f"<img src='{Path(src).name}' "
                        f"style='width:{width_px}px;display:block'></body></html>", encoding="utf-8")
        subprocess.run([exe, "--headless=new", "--disable-gpu", f"--screenshot={png}",
                        f"--window-size={width_px},{width_px * 2}", "--hide-scrollbars",
                        html.as_uri()], check=True, capture_output=True)


def set_dpi(png: Path, dpi: int) -> None:
    """Record the print resolution in the PNG (pHYs chunk), so it prints at its real size."""
    data = png.read_bytes()
    per_m = round(dpi / 0.0254)
    body = b"pHYs" + struct.pack(">IIB", per_m, per_m, 1)
    chunk = struct.pack(">I", 9) + body + struct.pack(">I", zlib.crc32(body))
    end_ihdr = 8 + 25  # signature, then the IHDR chunk (always first, 25 bytes)
    # walk the chunks up to the image data: pHYs must come before the first IDAT
    head, i = b"", end_ihdr
    while data[i + 4:i + 8] != b"IDAT":
        size = 12 + struct.unpack(">I", data[i:i + 4])[0]  # length, type, data, CRC
        if data[i + 4:i + 8] != b"pHYs":
            head += data[i:i + size]
        i += size
    png.write_bytes(data[:end_ihdr] + chunk + head + data[i:])


def values_svg(svg_text: str) -> str:
    """Greyscale + contrast filter: judge the values without being distracted by the red."""
    flt = ('<defs><filter id="v" color-interpolation-filters="sRGB"><feColorMatrix type="saturate" values="0"/>'
           '<feComponentTransfer><feFuncR type="discrete" tableValues="0 .55 .55 .55 .8 .8 1 1"/>'
           '<feFuncG type="discrete" tableValues="0 .55 .55 .55 .8 .8 1 1"/><feFuncB type="discrete" tableValues="0 .55 .55 .55 .8 .8 1 1"/>'
           '</feComponentTransfer></filter></defs>')
    head, rest = svg_text.split(">", 1)
    return f'{head}>{flt}<g filter="url(#v)">{rest.rsplit("</svg>", 1)[0]}</g></svg>'


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg")
    ap.add_argument("--out", help="output folder (default: <flash>_render)")
    a = ap.parse_args()
    d = load_design(a.svg)
    out = Path(a.out) if a.out else d.path.with_name(d.path.stem + "_render")
    out.mkdir(parents=True, exist_ok=True)
    pv = to_str(preview_svg(d))
    render(pv, out / "preview.png", 700)
    # 2 cm wide seen on a screen ≈ 75 px: beyond that, detail does not exist at a distance.
    render(pv, out / "thumbnail.png", 75)
    render(values_svg(pv), out / "values.png", 500)
    render(plate(a.svg), out / "plate.png", 1400)
    for f in ("preview.png", "thumbnail.png", "values.png", "plate.png"):
        print(out / f)
    return 0


if __name__ == "__main__":
    sys.exit(main())
