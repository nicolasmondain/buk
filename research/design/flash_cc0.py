#!/usr/bin/env python3
"""Library of classic flashes imported from public domain (CC0) sheets.

  python3 research/design/flash_cc0.py            # import everything into skills/buk/assets/classics/
  python3 research/design/flash_cc0.py rose anchor_usn

The source images (not versioned) go into research/design/images/ under the names below;
URLs and licenses: research/design/SOURCES_CC0.md. Without the images, the SVGs already generated
in skills/buk/assets/classics/ remain usable as they are.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "research" / "design" / "images"
OUT = ROOT / "skills" / "buk" / "assets" / "classics"   # SVGs: shipped with the skill
RENDERS = ROOT / "flashes" / "_classics"                 # previews for the README
SCRIPTS = ROOT / "skills" / "buk" / "scripts"

# name: (image, scale of the reference grid, (x0, y0, x1, y1) on that grid, width mm, title)
# The grid = image reduced to 1000 px on its longest side; scale = 1000 / original longest side.
CROPS = {
    "rose":             ("saam_C", .5208, (395, 340, 645, 745), 60, "Rose"),
    "swallow_friends":  ("saam_C", .5208, (75, 335, 345, 685), 70, "Swallow FRIENDS"),
    "swallow":          ("saam_C", .5208, (668, 468, 912, 708), 65, "Swallow"),
    "cross_father":     ("saam_C", .5208, (412, 45, 622, 312), 60, "Cross FATHER"),
    "butterfly":        ("saam_C", .5208, (80, 86, 362, 284), 70, "Butterfly"),
    "dagger_moon":      ("saam_A", .5208, (378, 58, 502, 292), 40, "Dagger and moon"),
    "ship":             ("saam_A", .5208, (382, 330, 595, 728), 60, "Three-master"),
    "shield_heart":     ("saam_E", .5208, (68, 103, 268, 330), 55, "Shield heart"),
    "anchor_usn":       ("saam_E", .5208, (622, 378, 892, 718), 70, "Anchor U.S.N."),
    "dagger_death":     ("saam_F", .5208, (400, 78, 568, 552), 45, "Death before dishonor"),
    "cards_lucky":      ("saam_B", .5208, (638, 78, 952, 338), 80, "Cards LUCKY"),
    "skull_dead_sport": ("saam_B", .5208, (672, 398, 918, 692), 70, "Skull DEAD SPORT"),
}


def import_flash(name):
    im, sc, box, w, title = CROPS[name]
    src = IMAGES / f"{im}.jpg"
    if not src.exists():
        print(f"  ! {src.name} missing (see SOURCES_CC0.md): {name} skipped")
        return False
    OUT.mkdir(parents=True, exist_ok=True)
    crop = [str(round(v / sc)) for v in box]
    svg = OUT / f"{name}.svg"
    subprocess.run([sys.executable, SCRIPTS / "buk_flash_import.py", src, "--crop", *crop, "--width-mm", str(w),
                    "--title", title, "-o", svg], check=True, capture_output=True)
    r = subprocess.run([sys.executable, SCRIPTS / "buk_validate.py", svg], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stdout)
    RENDERS.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, SCRIPTS / "buk_stencil.py", svg, "--preview-only", "--out", RENDERS / f"{name}_render"],
                   check=True, capture_output=True)
    print(f"  {name}: {svg.relative_to(ROOT)}")
    return True


if __name__ == "__main__":
    for name in sys.argv[1:] or CROPS:
        import_flash(name)
