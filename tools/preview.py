# -*- coding: utf-8 -*-
# Renders a contact sheet of all sprites for a quick eyeball check.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_assets import (write_png, grid_to_pixels, DOG, DOG_FRAMES, POOP, poop1,
                          FOOD, meal, snack, ICON, ICONS, HEART, heart_full,
                          heart_empty, ARROW, arrow_l, arrow_r, F_ON, FONT_FRAMES)

def enlarge(grid, pal, s=8):
    w, h, px = grid_to_pixels(grid, pal)
    out = []
    for row in px:
        big = [c for cell in row for c in [cell] * s]
        for _ in range(s):
            out.append(big)
    return out

groups = [
    ("dog", [enlarge(g, DOG) for g in DOG_FRAMES]),
    ("misc", [enlarge(poop1, POOP), enlarge(meal, FOOD), enlarge(snack, FOOD)]
             + [enlarge(g, ICON) for g in ICONS]
             + [enlarge(heart_full, HEART), enlarge(heart_empty, HEART)]
             + [enlarge(arrow_l, ARROW), enlarge(arrow_r, ARROW)]),
    ("font", [enlarge(g, F_ON, 10) for g in FONT_FRAMES]),
]

sheet = []
for label, frames in groups:
    fh = max(len(f) for f in frames); fw = max(len(f[0]) for f in frames)
    pad = lambda f: f + [[(40, 40, 48, 255)] * len(f[0])
                         for _ in range(fh - len(f))]
    row = [[] for _ in range(fh)]
    for f in frames:
        f = pad(f)
        for r in range(fh):
            row[r] += f[r] + [(40, 40, 48, 255)] * 4
    sheet += row + [[(40, 40, 48, 255)] * len(row[0]) for _ in range(12)]

W = max(len(r) for r in sheet)
sheet = [r + [(40, 40, 48, 255)] * (W - len(r)) for r in sheet]
write_png(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
          "tools", "preview.png"), W, len(sheet), sheet)
print("preview.png written", W, "x", len(sheet))
