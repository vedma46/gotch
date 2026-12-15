# -*- coding: utf-8 -*-
"""
Iteratively opens the project with GameMaker's ProjectTool and auto-fixes
schema errors it reports:
  - 'Field "X": expected'            -> adds the field with a guessed default
  - 'Field X already exists'         -> removes the field
  - 'End of JSON object bracket'     -> removes the offending extra field
Usage: python tools/fix_project.py
"""
import json, os, re, subprocess, sys, collections

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
PROJECT = os.path.join(ROOT, "Gotchi.yyp")
PTOOL = r"D:\gml\GameMaker-LTS2026\packages\gm-tools\project-tool-win-x64\ProjectTool.exe"

def guess_default(field):
    f = field.lower()
    if "colour" in f or "color" in f: return 255
    if any(k in f for k in ("path", "name", "file", "dir", "splash", "icon",
                            "license", "nsis", "cert", "description", "info",
                            "guid", "appid", "executable", "image",
                            "company", "publisher", "product")): return ""
    if "version" in f: return "1.0.0.0"
    if any(k in f for k in ("margin", "scale", "size", "depth", "rate",
                            "speed", "type", "mode", "index", "count",
                            "width", "height", "target")): return 0
    if f.endswith("id") or "guid" in f: return "00000000-0000-0000-0000-000000000000"
    if f.startswith("option_") or f.startswith("enable") or f.startswith("use"): return False
    return False

# GM json tolerates trailing commas; python's json does not -> strip them
def load_gmjson(path):
    txt = open(path, encoding="utf-8").read()
    txt = re.sub(r",(\s*[}\]])", r"\1", txt)
    return json.loads(txt)

def save(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=4)
        f.write("\n")

def add_field(path, field, line_hint):
    obj = load_gmjson(path)
    if isinstance(obj, dict) and field not in obj:
        obj[field] = guess_default(field)
        save(path, obj)
        return f"{path}: +{field}={obj[field]!r}"
    return f"{path}: {field} already present?"

def remove_field_at(path, field):
    """remove a top-level field preserving order"""
    obj = load_gmjson(path)
    if field in obj:
        del obj[field]
        save(path, obj)
        return f"{path}: -{field}"
    return f"{path}: {field} not found"

def remove_field_on_line(path, line_no):
    """drop the JSON key that starts on the given 1-based line"""
    lines = open(path, encoding="utf-8").read().splitlines()
    i = line_no - 1
    m = re.match(r'\s*"([^"]+)"\s*:', lines[i])
    if not m:
        return f"{path}: line {line_no} not a field"
    key = m.group(1)
    # find end of this entry: next line at same indent starting a new key or }
    indent = len(lines[i]) - len(lines[i].lstrip())
    j = i + 1
    while j < len(lines):
        l = lines[j]
        ind = len(l) - len(l.lstrip())
        if ind <= indent and (re.match(r'\s*"[^"]+"\s*:', l) or l.strip() in ("}", "},", "]", "],")):
            break
        j += 1
    del lines[i:j]
    txt = "\n".join(lines)
    txt = re.sub(r",(\s*[}\]])", r"\1", txt)   # fix trailing comma
    open(path, "w", encoding="utf-8").write(txt + "\n")
    return f"{path}: removed field '{key}' at line {line_no}"

err_re = re.compile(r"^(.*?)\((\d+),(\d+)\): Error: (.*)$", re.M)

for attempt in range(60):
    r = subprocess.run([PTOOL, "PROJECT", "OPEN", f"SOURCE={PROJECT}"],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    out = r.stdout + r.stderr
    if "Cannot load project" not in out and "Failed" not in out:
        print("=== SUCCESS: project loads cleanly ===")
        print(out[-600:])
        break

    fixes = []
    for m in err_re.finditer(out):
        fpath, line, col, msg = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
        fpath = fpath.replace("/", os.sep)
        if not os.path.exists(fpath):
            fpath = os.path.join(ROOT, fpath)
        fm = re.search(r'Field "([^"]+)": expected', msg)
        if fm:
            fixes.append(add_field(fpath, fm.group(1), line))
            continue
        fm = re.search(r"Field '([^']+)' already exists", msg)
        if fm:
            fixes.append(remove_field_at(fpath, fm.group(1)))
            continue
        if "End of JSON object bracket" in msg:
            fixes.append(remove_field_on_line(fpath, line))
            continue
        if "string enclosed in quotation marks" in msg:
            # find non-string option_*id*/guid fields and make them strings
            obj = load_gmjson(fpath)
            changed = False
            for k, v in list(obj.items()):
                kl = k.lower()
                if (kl.endswith("id") or "guid" in kl) and not isinstance(v, str):
                    obj[k] = "00000000-0000-0000-0000-000000000000"; changed = True
            if changed:
                save(fpath, obj)
                fixes.append(f"{fpath}: coerced *id fields to string")
            else:
                fixes.append(f"UNHANDLED {fpath}:{line}: {msg}")
            continue
        fixes.append(f"UNHANDLED {fpath}:{line}: {msg}")

    if not fixes or all(f.startswith("UNHANDLED") for f in fixes):
        print("=== stuck ===")
        print(out[-1500:])
        break
    for f in fixes:
        print("fix:", f)
else:
    print("=== exceeded max attempts ===")
