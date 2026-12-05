#!/usr/bin/env python3
"""Check a TWRP theme directory for anything that would make TWRP reject it.

TWRP loads a zip theme in one pass: ui.xml plus its includes, the resources it
declares, and the language files it ships. A reference to a file that is not in
the zip makes that resource fail, and the theme is abandoned for the stock one.
This walks every reference the theme makes and reports missing targets.
"""

import os
import re
import sys
import struct
import zipfile

THEME = sys.argv[1] if len(sys.argv) > 1 else "."

problems = []


def read(p):
    try:
        return open(p, encoding="utf-8-sig", errors="replace").read()
    except FileNotFoundError:
        return None


ui = read(os.path.join(THEME, "ui.xml"))
if ui is None:
    sys.exit("ui.xml not found")

xmls = ["ui.xml"] + re.findall(r'<xmlfile name="([^"]+)"', ui)
texts = {}
for f in xmls:
    t = read(os.path.join(THEME, f))
    if t is None:
        problems.append(f"ui.xml includes {f}, which is missing")
    else:
        texts[f] = t

blob = "\n".join(texts.values())

# 1. images declared in <image name= filename=>
for name, fn in re.findall(r'<image name="([A-Za-z0-9_]+)" filename="([^"]+)"', blob):
    base = os.path.join(THEME, "images", fn)
    if not (os.path.exists(base + ".png") or os.path.exists(base)):
        problems.append(f"image '{name}' needs images/{fn}(.png), missing")

# 2. images referenced by filename in layouts (e.g. <image resource="x"/>)
declared = set(re.findall(r'<image name="([A-Za-z0-9_]+)"', blob))
for ref in set(re.findall(r'<image resource="([A-Za-z0-9_]+)"', blob)) | \
           set(re.findall(r'highlightresource="([A-Za-z0-9_]+)"', blob)):
    if ref not in declared:
        problems.append(f"layout uses image '{ref}', not declared")

# 3. animation frames
for name, fn in re.findall(r'<animation name="([A-Za-z0-9_]+)" filename="([^"]+)"', blob):
    frames = [f for f in os.listdir(os.path.join(THEME, "images"))
              if f.startswith(fn) and f.endswith(".png")]
    if not frames:
        problems.append(f"animation '{name}' needs images/{fn}NNN.png, none found")

# 4. fonts declared
for name, fn in re.findall(r'<font name="([A-Za-z0-9_-]+)" filename="([^"]+)"', blob):
    if not os.path.exists(os.path.join(THEME, "fonts", fn)):
        problems.append(f"font '{name}' needs fonts/{fn}, missing")

# 5. language files and their fontoverrides
langdir = os.path.join(THEME, "languages")
if os.path.isdir(langdir):
    for lf in sorted(os.listdir(langdir)):
        if not lf.endswith(".xml"):
            continue
        t = read(os.path.join(langdir, lf)) or ""
        for fn in re.findall(r'type="fontoverride"[^>]*filename="([^"]+)"', t):
            if not os.path.exists(os.path.join(THEME, "fonts", fn)):
                problems.append(f"languages/{lf} overrides with fonts/{fn}, missing")

# 6. preview
for fn in re.findall(r'<preview>([^<]+)</preview>', blob):
    if not os.path.exists(os.path.join(THEME, fn)):
        problems.append(f"<preview> points at {fn}, missing")

# 7. templates and styles used but not defined
tdefs = set(re.findall(r'<template name="([A-Za-z0-9_]+)"', blob))
for t in set(re.findall(r'<template name="([A-Za-z0-9_]+)"\s*/>', blob)) - tdefs:
    problems.append(f"template '{t}' used, not defined")
sdefs = set(re.findall(r'<style name="([A-Za-z0-9_]+)"', blob))
for s in set(re.findall(r'style="([A-Za-z0-9_]+)"', blob)) - sdefs:
    problems.append(f"style '{s}' used, not defined")

# 8. themeversion
m = re.search(r'<themeversion>(\d+)</themeversion>', blob)
if not m:
    problems.append("no <themeversion>: TWRP 3.7 needs 5")
else:
    print(f"themeversion = {m.group(1)}")

if problems:
    print(f"\n{len(problems)} 个问题:")
    for p in problems:
        print("  - " + p)
    sys.exit(1)
print("引用完整，无缺失")
