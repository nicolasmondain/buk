"""End-to-end tests of the buk skill (standard library only; the research tests are
skipped if pyyaml is not installed)."""
from __future__ import annotations

import io
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zlib
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "buk" / "scripts"
FLASH = ROOT / "skills" / "buk" / "assets" / "flash" / "dagger_heart.svg"
sys.path.insert(0, str(SCRIPTS))

import buk_lib  # noqa: E402
from buk_validate import validate  # noqa: E402

try:
    import yaml  # noqa: F401
    HAS_YAML = True
except ImportError:
    HAS_YAML = False


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True)


BAD = """<svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 40 40">
  <g id="z" data-buk-kind="zone" data-technique="solid-blue" data-needle="RX9" data-ink="blue" data-order="0">
    <path fill="#0000FF" d="M5 5 L30 5 L30 30"/>
  </g>
</svg>"""


class TestGeometry(unittest.TestCase):
    def test_path_relative_and_absolute_agree(self):
        a, ca = buk_lib.path_subpaths("M0 0 L10 0 L10 10 Z")
        b, cb = buk_lib.path_subpaths("m0 0 l10 0 l0 10 z")
        self.assertEqual(a[0][:3], b[0][:3])
        self.assertTrue(ca[0] and cb[0])
        self.assertAlmostEqual(buk_lib.poly_area(a[0]), 50.0)

    def test_label_point_inside(self):
        polys, _ = buk_lib.path_subpaths("M0 0 L20 0 L20 4 L4 4 L4 20 L0 20 Z")  # L concave
        x, y, m = buk_lib.label_point(polys)
        self.assertTrue(buk_lib.inside((x, y), polys))
        self.assertGreater(m, 0)


class TestValidate(unittest.TestCase):
    def test_example_flash_is_valid(self):
        r = validate(FLASH)
        self.assertEqual(r["errors"], [], r["errors"])
        self.assertGreater(r["info"]["ratios_pct"]["black"], 10)

    def test_bad_flash_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.svg"
            p.write_text(BAD, encoding="utf-8")
            errs = " ".join(validate(p)["errors"])
        for needle in ("mm", "solid-blue", "RX9", "blue", "data-order", "outside the palette", "not closed"):
            self.assertIn(needle, errs)


class TestStencil(unittest.TestCase):
    def test_generates_all_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(SCRIPTS / "buk_stencil.py", FLASH, "--by", "both", "--out", tmp, "--mirror")
            self.assertEqual(r.returncode, 0, r.stderr)
            files = {p.name for p in Path(tmp).iterdir()}
            for f in ("sheet.html", "preview.svg", "stencil-master.svg", "sequence.json",
                      "stencil-needle-rl11-black.svg", "stencil-technique-whip.svg"):
                self.assertIn(f, files)
            self.assertFalse([f for f in files if f.endswith(".png")])  # PNGs only with --png
            master = (Path(tmp) / "stencil-master.svg").read_text(encoding="utf-8")
            self.assertIn("scale(-1,1)", master)
            self.assertIn('width="87.5mm"', master)
            self.assertNotIn("#C1121F", master.upper())  # a stencil is black only
            seq = json.loads((Path(tmp) / "sequence.json").read_text(encoding="utf-8"))
            orders = [e["order"] for e in seq["steps"]]
            self.assertEqual(orders, sorted(orders))
            self.assertEqual(seq["steps"][0]["technique"], "bold-line")

    @unittest.skipUnless(shutil.which("rsvg-convert"), "no render engine (brew install librsvg)")
    def test_png_prints_at_real_size(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(SCRIPTS / "buk_stencil.py", FLASH, "--by", "needle", "--out", tmp, "--png")
            self.assertEqual(r.returncode, 0, r.stderr)
            svgs = {p.stem for p in Path(tmp).glob("stencil-*.svg")}
            self.assertEqual(svgs, {p.stem for p in Path(tmp).glob("stencil-*.png")})
            for png in Path(tmp).glob("stencil-*.png"):
                data = png.read_bytes()
                width_px = struct.unpack(">I", data[16:20])[0]
                self.assertEqual(data[37:41], b"pHYs", png.name)
                px_per_m = struct.unpack(">I", data[41:45])[0]
                self.assertEqual(px_per_m, 11811, png.name)  # 300 dpi
                self.assertAlmostEqual(width_px / px_per_m * 1000, 87.5, delta=0.2, msg=png.name)  # mm, as the SVG

    def test_png_without_engine_writes_nothing(self):
        import buk_render
        import buk_stencil
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "stencils"
            err = io.StringIO()
            with mock.patch.object(buk_render, "engine", return_value=None), redirect_stderr(err):
                code = buk_stencil.run([str(FLASH), "--out", str(out), "--png"])
            self.assertEqual(code, 1)
            self.assertFalse(out.exists())
            self.assertIn("brew install librsvg", err.getvalue())

    def test_calibration_png_without_engine_writes_nothing(self):
        import buk_render
        import buk_stencil
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "calibration"
            err = io.StringIO()
            with mock.patch.object(buk_render, "engine", return_value=None), redirect_stderr(err):
                code = buk_stencil.run(["--calibration", "--out", str(out), "--png"])
            self.assertEqual(code, 1)
            self.assertFalse(out.exists())
            self.assertIn(buk_render.NO_ENGINE, err.getvalue())

    def test_refuses_invalid_design(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.svg"
            p.write_text(BAD, encoding="utf-8")
            self.assertEqual(run(SCRIPTS / "buk_stencil.py", p, "--out", tmp).returncode, 1)

    def test_scale(self):
        with tempfile.TemporaryDirectory() as tmp:
            run(SCRIPTS / "buk_stencil.py", FLASH, "--by", "needle", "--scale", "2", "--out", tmp)
            self.assertIn('width="175mm"', (Path(tmp) / "stencil-master.svg").read_text(encoding="utf-8"))

    def test_calibration_sheet(self):
        import xml.etree.ElementTree as ET
        import buk_stencil
        with tempfile.TemporaryDirectory() as tmp:
            r = run(SCRIPTS / "buk_stencil.py", "--calibration", "--mirror", "--out", tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual({p.name for p in Path(tmp).iterdir()}, {"stencil-calibration.svg"})
            text = (Path(tmp) / "stencil-calibration.svg").read_text(encoding="utf-8")
            root = ET.fromstring(text)
            self.assertEqual(root.get("width"), "180mm")  # 1:1, fits an A4 stencil sheet
            self.assertIn("scale(-1,1)", text)
            colors = {e.get(k) for e in root.iter() for k in ("stroke", "fill")} - {None, "none"}
            self.assertEqual(colors, {"#000000", "#FFFFFF"})  # a stencil is black only
            # the sheet tests the very dash patterns the stencils use
            dashes = {e.get("stroke-dasharray") for e in root.iter()} - {None}
            self.assertEqual(dashes, {buk_stencil.ZONE_DASH[1], buk_stencil.GUIDE_DASH[1],
                                      buk_stencil.CONTEXT_DASH[1]})
            # the values the stencils printed before they were shared with the sheet
            self.assertEqual((buk_stencil.ZONE_DASH, buk_stencil.GUIDE_DASH, buk_stencil.CONTEXT_DASH,
                              buk_stencil.CODE_SIZES, buk_stencil.ARROW_WIDTH),
                             (("0.25", "0.8 0.8"), ("0.25", "0.4 1.6"), ("0.2", "0.6 0.8"), (1.6, 3.2), "0.3"))
            for e in root.iter():  # nothing drawn outside the sheet
                for keys, hi in ((("x", "x1", "x2", "cx"), 180), (("y", "y1", "y2", "cy"), 140)):
                    for k in keys:
                        if e.get(k) is not None:
                            self.assertTrue(0 <= float(e.get(k)) <= hi, (e.tag, k, e.get(k)))
        self.assertNotIn("scale(-1,1)", buk_stencil.to_str(buk_stencil.calibration_svg(False)))

    @unittest.skipUnless(shutil.which("rsvg-convert"), "no render engine (brew install librsvg)")
    def test_calibration_sheet_as_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = run(SCRIPTS / "buk_stencil.py", "--calibration", "--png", "--out", tmp)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual({p.name for p in Path(tmp).iterdir()},
                             {"stencil-calibration.svg", "stencil-calibration.png"})

    def test_flash_required_without_calibration(self):
        self.assertEqual(run(SCRIPTS / "buk_stencil.py").returncode, 2)

    def test_calibration_refuses_a_flash_or_a_scale(self):
        with tempfile.TemporaryDirectory() as tmp:
            for extra in ([FLASH], ["--scale", "2"]):
                r = run(SCRIPTS / "buk_stencil.py", "--calibration", "--out", tmp, *extra)
                self.assertEqual(r.returncode, 2, extra)
            self.assertEqual(list(Path(tmp).iterdir()), [])


def png_chunk(kind: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def png_chunks(data: bytes) -> list[tuple[bytes, bytes, bool]]:
    """(type, data, CRC valid) of every chunk after the signature."""
    out, i = [], 8
    while i < len(data):
        n = struct.unpack(">I", data[i:i + 4])[0]
        kind, body = data[i + 4:i + 8], data[i + 8:i + 8 + n]
        crc = struct.unpack(">I", data[i + 8 + n:i + 12 + n])[0]
        out.append((kind, body, crc == zlib.crc32(kind + body)))
        i += 12 + n
    return out


class TestSetDpi(unittest.TestCase):
    # one 4 px greyscale row, stored uncompressed so the bytes "pHYs" sit in the image data
    IHDR = png_chunk(b"IHDR", struct.pack(">IIBBBBB", 4, 1, 8, 0, 0, 0, 0))
    PIXELS = zlib.compress(b"\x00pHYs", 0)
    IDAT = png_chunk(b"IDAT", PIXELS)
    IEND = png_chunk(b"IEND", b"")
    OURS = struct.pack(">IIB", 11811, 11811, 1)  # 300 dpi in px per metre, unit metre

    def set_dpi(self, *chunks: bytes) -> list[tuple[bytes, bytes, bool]]:
        from buk_render import set_dpi
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "a.png"
            p.write_bytes(b"\x89PNG\r\n\x1a\n" + b"".join(chunks))
            set_dpi(p, 300)
            return png_chunks(p.read_bytes())

    def test_adds_phys_after_ihdr(self):
        chunks = self.set_dpi(self.IHDR, self.IDAT, self.IEND)
        self.assertEqual([c[0] for c in chunks], [b"IHDR", b"pHYs", b"IDAT", b"IEND"])
        self.assertEqual(chunks[1][1], self.OURS)
        self.assertTrue(all(c[2] for c in chunks))
        self.assertEqual(chunks[2][1], self.PIXELS)  # image data intact

    def test_replaces_existing_phys(self):
        old = png_chunk(b"pHYs", struct.pack(">IIB", 2835, 2835, 1))
        gama = png_chunk(b"gAMA", struct.pack(">I", 45455))
        chunks = self.set_dpi(self.IHDR, gama, old, self.IDAT, self.IEND)
        self.assertEqual([c[0] for c in chunks], [b"IHDR", b"pHYs", b"gAMA", b"IDAT", b"IEND"])
        self.assertEqual(chunks[1][1], self.OURS)
        self.assertTrue(all(c[2] for c in chunks))


COMPONENTS = ROOT / "skills" / "buk" / "assets" / "components"


class TestComponents(unittest.TestCase):
    def test_motifs_are_valid_and_plates_build(self):
        sys.path.insert(0, str(COMPONENTS))
        from buk_components import Flash, rose, leaf, swallow, banner, nautical_star, drop
        from buk_plate import plate
        with tempfile.TemporaryDirectory() as tmp:
            f = Flash("Test", 170, 70)
            rose(f, 30, 30, 18); leaf(f, 12, 45, 14, angle=160)
            swallow(f, 100, 30, 30); banner(f, 120, 165, 55, 9)
            nautical_star(f, 150, 22, 12); drop(f, 60, 60, 2)
            p = Path(tmp) / "t.svg"
            f.write(p)
            r = validate(p)
            self.assertEqual(r["errors"], [], r["errors"])
            self.assertIn("4 · Color", plate(p))


class TestClassics(unittest.TestCase):
    def test_classics_valid_and_masking_cuts_behind(self):
        sys.path.insert(0, str(COMPONENTS))
        from buk_components import Flash
        from buk_classics import (anchor, text_banner, card, heart, skull, dagger, die,
                                  horseshoe, lettering, GLYPHS)
        f = Flash("T", 260, 90)
        horseshoe(f, 20, 40, 36); die(f, 55, 40, 10); card(f, 85, 40, 40, "A", "spades")
        anchor(f, 125, 40, 60); skull(f, 165, 40, 40); dagger(f, 200, 45, 70); heart(f, 235, 30, 30)
        lettering(f, "".join(k for k in GLYPHS if k.isalnum())[:10], 130, 82, 7)
        n_red = len(f.layers["red"])
        text_banner(f, "MOM", 235, 30, 40)
        self.assertEqual(len(f.layers["red"]), n_red)  # the heart is cut, not removed
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "c.svg"
            f.write(p)
            r = validate(p)
            self.assertEqual(r["errors"], [], r["errors"])

    def test_alphabet_complete(self):
        sys.path.insert(0, str(COMPONENTS))
        from buk_classics import GLYPHS
        for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
            self.assertIn(c, GLYPHS)


class TestBestiary(unittest.TestCase):
    def test_bestiary_valid(self):
        sys.path.insert(0, str(COMPONENTS))
        from buk_components import Flash
        from buk_bestiary import ship, flames, panther, lighthouse, pinup, snake, web
        f = Flash("B", 520, 90)
        for i, fn in enumerate((panther, snake, lighthouse, pinup)):
            fn(f, 40 + i * 100, 45, 60)
        web(f, 450, 40, 20); ship(f, 300, 80, 40); flames(f, 480, 85, 40, 30)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "b.svg"
            f.write(p)
            r = validate(p)
            self.assertEqual(r["errors"], [], r["errors"])


class TestMaskShape(unittest.TestCase):
    def test_lines_under_shape_are_removed(self):
        sys.path.insert(0, str(COMPONENTS))
        from buk_components import Flash
        f = Flash("M", 40, 40)
        f.add("outline", "M0 20 L40 20")
        f.mask_shape("M10 10 L30 10 L30 30 L10 30 Z")
        d = f.layers["outline"][0][0]
        xs = [float(v) for v in d.replace("M", " ").replace("L", " ").split()[0::2]]
        self.assertFalse(any(10.5 < x < 29.5 for x in xs))
        self.assertEqual(d.count("M"), 2)


class TestImport(unittest.TestCase):
    def test_import_synthetic_flash(self):
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.skipTest("opencv not installed")
        img = np.full((400, 300, 3), (120, 205, 225), np.uint8)  # yellow paper (BGR)
        cv2.circle(img, (150, 200), 100, (40, 40, 190), -1)      # red fill
        cv2.circle(img, (150, 200), 100, (25, 25, 25), 4)        # pen line
        cv2.line(img, (150, 110), (150, 290), (25, 25, 25), 4)
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "f.png", Path(tmp) / "f.svg"
            cv2.imwrite(str(src), img)
            r = run(SCRIPTS / "buk_flash_import.py", src, "--width-mm", "50", "-o", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            v = validate(out)
            self.assertEqual(v["errors"], [], v["errors"])
            txt = out.read_text(encoding="utf-8")
            self.assertIn('data-technique="solid-red"', txt)
            self.assertIn('data-technique="bold-line"', txt)


class TestTrace(unittest.TestCase):
    INK = (25, 25, 25)

    def setUp(self):
        try:
            import cv2
            import numpy as np
        except ImportError:
            self.skipTest("opencv not installed")
        self.cv2, self.np = cv2, np

    def canvas(self, h=400):
        img = self.np.full((h, 600, 3), 255, self.np.uint8)      # 60 mm wide: 10 px per mm
        self.cv2.rectangle(img, (20, 20), (580, h - 20), self.INK, 8)  # frame: the silhouette
        return img

    def trace(self, img, title="Test"):
        """Trace `img` (60 mm wide), check the output is valid, return {technique: [path elements]} and the root."""
        import xml.etree.ElementTree as ET
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "t.png", Path(tmp) / "t.svg"
            self.cv2.imwrite(str(src), img)
            r = run(SCRIPTS / "buk_trace.py", src, "--width-mm", "60", "--title", title, "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(validate(out)["errors"], [])
            root = ET.parse(out).getroot()
        return {g.get("data-technique"): list(g) for g in root}, root

    def test_trace_reads_masses_lines_shading_and_colors(self):
        cv2, ink = self.cv2, self.INK
        img = self.canvas(600)
        cv2.circle(img, (160, 170), 110, ink, -1)                 # 22 mm disc: a mass
        cv2.circle(img, (430, 170), 70, ink, 6)                   # 0.6 mm ring: a closed line
        cv2.rectangle(img, (330, 330), (540, 400), (20, 110, 170), -1)  # dark gold (gray ~118): skin
        cv2.circle(img, (160, 450), 60, (40, 40, 190), -1)        # red
        for x in range(334, 540, 9):                              # hatching: shading
            cv2.line(img, (x, 430), (x, 560), ink, 4)
        title = 'Rose & "Dagger"'
        layers, root = self.trace(img, title)
        self.assertEqual(root.get("data-buk-title"), title)
        d = {k: [p.get("d") for p in v] for k, v in layers.items()}
        self.assertEqual(set(d), {"bold-line", "lining", "whip", "solid-black", "solid-red"})
        self.assertEqual(len(d["solid-black"]), 1)                # the disc only: gold is not black
        self.assertIn("C", d["solid-black"][0])                   # curves, not straight segments
        self.assertTrue(any(p.endswith("Z") for p in d["lining"]))  # the ring stays closed
        self.assertEqual(len(d["whip"]), 1)
        self.assertIsNone(layers["whip"][0].get("data-direction"))  # even hatching: no fade

    def test_hatching_fade_gives_its_direction(self):
        for expected in (0, 270):                                 # 0 = to the right, 270 = upwards
            img = self.canvas()
            t, gap = 0, 3.0
            while t < 270:                                        # dense at the start, light toward `expected`
                x, y = 100 + int(t), 340 - int(t)
                if expected == 0:
                    self.cv2.line(img, (x, 100), (x, 300), self.INK, 3)
                else:
                    self.cv2.line(img, (150, y), (450, y), self.INK, 3)
                t, gap = t + 4 + gap, gap * 1.25
            layers, _ = self.trace(img)
            self.assertEqual(set(layers) & {"whip", "pepper"}, {"whip"})
            angles = [p.get("data-direction") for p in layers["whip"]]
            self.assertTrue(angles)
            for a in map(int, angles):                            # an integer in [0, 360)
                self.assertTrue(0 <= a < 360, a)
                self.assertLess(min(abs(a - expected), 360 - abs(a - expected)), 30, a)

    def test_dot_grid_is_pepper(self):
        img = self.canvas()
        for x in range(150, 450, 10):                             # 0.5 mm dots, 1 mm apart
            for y in range(120, 280, 10):
                self.cv2.circle(img, (x, y), 2, self.INK, -1)
        layers, _ = self.trace(img)
        self.assertIn("pepper", layers)
        self.assertNotIn("whip", layers)

    def test_lines_meeting_a_mass_are_not_shading(self):
        import math
        img = self.canvas()
        self.cv2.circle(img, (150, 200), 80, self.INK, -1)        # a mass, three lines fanning out of it
        for k in (-1, 0, 1):
            a = math.radians(k * 8)
            self.cv2.line(img, (225, 200), (int(225 + 300 * math.cos(a)), int(200 + 300 * math.sin(a))), self.INK, 6)
        layers, _ = self.trace(img)
        self.assertEqual(set(layers) & {"whip", "pepper"}, set())

    def hatching(self, img, x0, bar=False, shape=lambda t: 0):
        """Twelve strokes 0.9 mm apart from x0, bent by `shape(t)` px along their length; `bar` joins six of them."""
        for x in range(x0, x0 + 108, 9):
            pts = self.np.array([(x + int(shape(t)), 120 + 7 * t) for t in range(21)])
            self.cv2.polylines(img, [pts], False, self.INK, 4)
        if bar:
            self.cv2.line(img, (x0, 160), (x0 + 45, 230), self.INK, 4)

    def test_tilted_or_bowed_hatching_is_still_shading(self):
        import math
        for shape in (lambda t: 2 * t, lambda t: 25 * math.sin(math.pi * t / 20)):
            img = self.canvas()
            self.hatching(img, 240, shape=shape)
            layers, _ = self.trace(img)
            self.assertIn("whip", layers)

    def test_forked_blots_do_not_cancel_shading_elsewhere(self):
        import math
        for technique in ("whip", "pepper"):
            with self.subTest(technique=technique):
                img = self.canvas()
                self.hatching(img, 100, bar=True)  # left: a forked blot, not a shading zone
                if technique == "whip":
                    self.hatching(img, 380, shape=lambda t: 25 * math.sin(math.pi * t / 20))
                else:
                    for x in range(380, 490, 10):
                        for y in range(120, 260, 10):
                            self.cv2.circle(img, (x, y), 2, self.INK, -1)
                layers, _ = self.trace(img)
                self.assertEqual(set(layers) & {"whip", "pepper"}, {technique})
                self.assertEqual(len(layers[technique]), 1)
                paths, _ = buk_lib.path_subpaths(layers[technique][0].get("d"))
                self.assertGreater(min(x for pts in paths for x, _ in pts), 30)  # right half only
                self.assertIn("lining", layers)

    def test_hole_of_a_dropped_shape_is_not_emitted(self):
        from buk_trace import PX_PER_MM, curve_paths
        mask = self.np.zeros((100, 100), self.np.uint8)
        self.cv2.circle(mask, (50, 50), int(0.7 * PX_PER_MM), 255, -1)   # 1.5 mm2 ring, under the 2 mm2 minimum
        self.cv2.circle(mask, (50, 50), int(0.35 * PX_PER_MM), 0, -1)
        self.assertEqual(curve_paths(mask, 0.05, 2.0), [])
        self.assertEqual(len(curve_paths(mask, 0.05, 1.0)), 1)   # kept above the minimum, with its hole
        self.assertEqual(curve_paths(mask, 0.05, 1.0)[0].count("M"), 2)


class TestRepo(unittest.TestCase):
    def test_classic_library_is_valid(self):
        lib = sorted((ROOT / "skills" / "buk" / "assets" / "classics").glob("*.svg"))
        self.assertGreaterEqual(len(lib), 10)
        for svg in lib:
            self.assertEqual(validate(svg)["errors"], [], svg.name)

    def test_retouch_classic(self):
        sys.path.insert(0, str(COMPONENTS))
        from buk_components import Flash
        from buk_classics import lettering
        f = Flash.from_svg(ROOT / "skills" / "buk" / "assets" / "classics" / "swallow_friends.svg")
        before = len(f.layers["details"])
        f.mask_shape("M27 67.5 L40 70.5 L53 77.5 L62 78.5 L63.5 82.5 L58 85 L46 81.5 L33 77 L26.5 73.5 Z")
        lettering(f, "MOM", 46.5, 77.6, 6.2, ang=24)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "m.svg"
            f.write(p)
            self.assertEqual(validate(p)["errors"], [])
        self.assertTrue(f.layers["red"])
        self.assertGreater(before, 0)

    def test_commands_are_namespaced_buk(self):
        cmds = ROOT / ".claude" / "commands"
        self.assertEqual([p.name for p in cmds.glob("*.md")], [], "commands outside the buk/ folder")
        self.assertTrue((cmds / "buk" / "flash.md").exists())
        for agent in (ROOT / ".claude" / "agents").glob("*.md"):
            self.assertTrue(agent.stem == "buk" or agent.stem.startswith("buk-"), agent.name)


class TestData(unittest.TestCase):
    def test_every_recommended_needle_exists(self):
        techniques, needles = buk_lib.load_data()
        for k, t in techniques.items():
            for n in t["recommended_needles"]:
                self.assertIn(n, needles, f"{k} recommends unknown {n}")


@unittest.skipUnless(HAS_YAML, "pyyaml not installed")
class TestResearch(unittest.TestCase):
    def test_coverage_stops_when_saturated(self):
        sys.path.insert(0, str(ROOT / "research" / "scripts"))
        import coverage
        cfg = {"stop": {"min_videos": 2, "min_channels": 2, "window": 3, "novelty_threshold": 0.2},
               "themes": {"lining": {"required": True}, "whip": {"required": False}}}
        notes = [{"video_id": f"v{i}", "channel": f"c{i}", "_file": f"v{i}.md",
                  "claims": [{"theme": "lining", "new": True}]} for i in range(2)]
        self.assertTrue(coverage.compute(notes, cfg)["stop"])
        self.assertFalse(coverage.compute(notes[:1], cfg)["stop"])

    def test_coverage_ignores_web_notes_for_the_stop(self):
        sys.path.insert(0, str(ROOT / "research" / "scripts"))
        import coverage
        cfg = {"stop": {"min_videos": 2, "min_channels": 2, "window": 2, "novelty_threshold": 0.5,
                        "max_videos": 3},
               "themes": {"lining": {"required": True}}}
        web = [{"video_id": f"web-{i}", "channel": f"forum{i}", "_file": f"web-{i}.md",
                "source_type": "web", "tier": "C",
                "claims": [{"theme": "lining", "new": False}]} for i in range(4)]
        r = coverage.compute(web, cfg)
        self.assertFalse(r["stop"])
        self.assertFalse(r["themes"]["lining"]["saturated"])
        self.assertEqual((r["themes"]["lining"]["videos"], r["themes"]["lining"]["web"]), (0, 4))
        self.assertEqual(r["web_notes"], 4)
        self.assertIn("4 web", coverage.report_md(r))

    def test_vtt_cleaning(self):
        sys.path.insert(0, str(ROOT / "research" / "scripts"))
        try:
            import harvest
        except SystemExit:
            self.skipTest("yt-dlp not installed")
        vtt = ("WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nhold the <c>machine</c>\n\n"
               "00:00:02.000 --> 00:00:04.000\nhold the machine\nlike a pen\n\n"
               "00:00:40.000 --> 00:00:42.000\nstretch the skin\n")
        txt = harvest.vtt_to_text(vtt)
        self.assertEqual(txt.count("hold the machine"), 1)
        self.assertIn("[00:40] stretch the skin", txt)


if __name__ == "__main__":
    unittest.main()
