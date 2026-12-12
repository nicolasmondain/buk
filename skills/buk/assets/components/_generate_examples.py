#!/usr/bin/env python3
"""Rebuild the example flashes of the pieces and their construction plates (make buk-motifs)."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from buk_components import (Flash, banner, drop, leaf, nautical_star,  # noqa: E402
                            rose, swallow)
from buk_bestiary import flames, lighthouse, panther, pinup, ship, snake, web  # noqa: E402
from buk_classics import (anchor, card, dagger, die, heart, horseshoe,  # noqa: E402
                          lettering, skull, suit, text_banner)

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[3] / "flashes" / "_motifs"
OUT.mkdir(parents=True, exist_ok=True)

R, cx, cy = 20, 35, 30
f = Flash("Rose", 70, 62, placement="calf")
leaf(f, cx - .78 * R, cy + .62 * R, 18, angle=160)
leaf(f, cx + .74 * R, cy + .64 * R, 18, angle=20)
leaf(f, cx + .76 * R, cy - .62 * R, 13, angle=-40)
rose(f, cx, cy, R)
f.write(OUT / "rose.svg")

f = Flash("Swallows", 150, 60, placement="chest")
swallow(f, 42, 30, 38, ang=-12, flip=True)
swallow(f, 108, 30, 38, ang=12)
f.write(OUT / "swallows.svg")

f = Flash("Pieces", 170, 60)
banner(f, 8, 72, 30, 11, fold=7)
nautical_star(f, 96, 30, 19)
leaf(f, 124, 40, 22, angle=-60)
leaf(f, 140, 44, 16, angle=-110, flip=True)
for x, y, s in ((156, 18, 2.6), (160, 33, 2.0), (154, 46, 3.0)):
    drop(f, x, y, s)
f.write(OUT / "pieces.svg")

f = Flash("Classics", 250, 80)
horseshoe(f, 22, 40, 40)
die(f, 58, 30, 11, faces=(5, 3, 6)); die(f, 70, 56, 9, faces=(1, 4, 2), ang=14)
card(f, 100, 40, 44, "A", "spades", ang=-8); card(f, 136, 42, 44, "K", "hearts", ang=8)
anchor(f, 176, 40, 62)
skull(f, 222, 40, 44)
f.write(OUT / "classics.svg")

f = Flash("Heart, dagger and suits", 150, 70)
heart(f, 30, 34, 44)
dagger(f, 75, 35, 62, ang=20)
for i, k in enumerate(("hearts", "diamonds", "spades", "clubs")):
    suit(f, k, 110 + (i % 2) * 22, 22 + (i // 2) * 26, 8)
f.write(OUT / "heart_dagger.svg")

f = Flash("Lettering", 170, 62)
lettering(f, "ABCDEFGHIJKLM", 85, 12, 9)
lettering(f, "NOPQRSTUVWXYZ", 85, 31, 9)
lettering(f, "0123456789 & !", 85, 50, 9)
f.write(OUT / "lettering.svg")

f = Flash("Compositions", 230, 104)
dagger(f, 40, 50, 88)
heart(f, 40, 61, 50)
text_banner(f, "MOM", 40, 74, 62)
anchor(f, 118, 48, 70)
text_banner(f, "HOLD FAST", 118, 40, 70)
horseshoe(f, 193, 30, 40)
text_banner(f, "LUCKY", 193, 50, 52)
die(f, 180, 78, 9, faces=(6, 1, 4), ang=-10); die(f, 206, 80, 9, faces=(3, 5, 2), ang=12)
f.write(OUT / "compositions.svg")

f = Flash("Bestiary", 240, 100)
panther(f, 52, 50, 76)
snake(f, 140, 54, 76)
flames(f, 206, 76, 50, 40)
f.write(OUT / "bestiary.svg")

f = Flash("Marine and pin-up", 260, 90)
web(f, 32, 45, 30)
ship(f, 105, 52, 72)
lighthouse(f, 170, 45, 74)
pinup(f, 226, 46, 70)
f.write(OUT / "marine_pinup.svg")

scripts = HERE.parent.parent / "scripts"
for name in ("rose", "swallows", "pieces", "classics", "heart_dagger", "lettering", "compositions", "bestiary",
             "marine_pinup"):
    svg = OUT / f"{name}.svg"
    r = subprocess.run([sys.executable, scripts / "buk_validate.py", svg], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout)
    subprocess.run([sys.executable, scripts / "buk_stencil.py", svg, "--preview-only",
                    "--out", OUT / f"{name}_render"], check=True, capture_output=True)
    subprocess.run([sys.executable, scripts / "buk_plate.py", svg, "--out", OUT / f"{name}.plate.svg"],
                   check=True, capture_output=True)
    print(OUT / f"{name}.svg")
