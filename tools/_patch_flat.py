# -*- coding: utf-8 -*-
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_assets.py")
src = open(p, encoding="utf-8").read()
flat = '"parent": {"name": PROJECT_NAME, "path": PROJECT_NAME + ".yyp"}'
for d in ("Sprites", "Sounds", "Scripts", "Objects", "Rooms"):
    old = '"parent": {"name": "%s", "path": "folders/%s.yy"}' % (d, d)
    src = src.replace(old, flat)
src = src.replace(
    '"Folders": [folder("Sprites"), folder("Sounds"), folder("Scripts"),\n                    folder("Objects"), folder("Rooms")],',
    '"Folders": [],')
open(p, "w", encoding="utf-8").write(src)
print("patched; flat parents:", src.count(flat), "| folders emptied:", '"Folders": []' in src)
