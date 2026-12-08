#!/usr/bin/env python3
"""Check every bundled font: does it load, and does it actually render?

For each font file under fonts/ (any depth):
  1. Read its family name with fc-scan (fontconfig).
  2. Render a small specimen SVG with ONLY that font file loaded.
  3. Render a control with a bogus family name and no font file.
  4. PASS if the two PNGs differ (the font was really applied) and
     resvg exited cleanly; FAIL otherwise.

Runs fully locally; prints a summary and lists failures.
Usage: python3 tools/font_check.py [--out-dir DIR]
"""
import argparse
import glob
import hashlib
import os
import subprocess
import sys
import tempfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESVG = os.path.join(ROOT, "tools", "bin", "resvg")
SPECIMEN = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="240" viewBox="0 0 900 240">
  <rect width="900" height="240" fill="#14213d"/>
  <text x="30" y="105" font-family="{fam}" font-size="72" fill="#ffffff">AaBbCc 123</text>
  <text x="30" y="205" font-family="{fam}" font-size="72" fill="#ffffff">&#12354;&#12356;&#12358; &#12450;&#12452;&#12454; &#28450;&#23383;</text>
</svg>
"""


def family_of(path):
    r = subprocess.run(["fc-scan", "--format", "%{family}", path],
                       capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout.strip():
        return None
    return r.stdout.split(",")[0].strip()


def render(svg_text, out_png, font_file=None, family=None):
    with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False,
                                     encoding="utf-8") as f:
        f.write(svg_text)
        svg_path = f.name
    cmd = [RESVG]
    if font_file:
        cmd += ["--use-font-file", font_file]
    if family:
        cmd += ["--font-family", family]
    cmd += [svg_path, out_png]
    r = subprocess.run(cmd, capture_output=True, text=True)
    os.unlink(svg_path)
    if r.returncode != 0 or not os.path.exists(out_png):
        return None
    with open(out_png, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=None)
    args = ap.parse_args()
    out_dir = args.out_dir or tempfile.mkdtemp(prefix="fontcheck-")

    files = sorted(set(
        glob.glob(os.path.join(ROOT, "fonts", "**", "*.ttf"), recursive=True) +
        glob.glob(os.path.join(ROOT, "fonts", "**", "*.otf"), recursive=True) +
        glob.glob(os.path.join(ROOT, "fonts", "**", "*.ttc"), recursive=True)))
    print(f"fonts found: {len(files)}")

    control = render(SPECIMEN.format(fam="NoSuchFamilyXYZ"),
                     os.path.join(out_dir, "_control.png"))
    if control is None:
        print("FAIL: control render failed (resvg problem)")
        return 1

    fails = []
    for i, path in enumerate(files, 1):
        rel = os.path.relpath(path, ROOT)
        fam = family_of(path)
        if fam is None:
            fails.append((rel, "fc-scan could not read family"))
            continue
        svg = SPECIMEN.format(fam=escape(fam, {'"': "&quot;"}))
        h = render(svg, os.path.join(out_dir, f"f{i}.png"),
                   font_file=path, family=fam)
        if h is None:
            fails.append((rel, "resvg failed"))
        elif h == control:
            fails.append((rel, f"font not applied (family: {fam})"))
        else:
            print(f"PASS {rel} ({fam})")

    print(f"\n== summary: {len(files) - len(fails)}/{len(files)} PASS, {len(fails)} FAIL ==")
    for rel, why in fails:
        print(f"FAIL {rel}: {why}")
    return 0 if not fails else 2


if __name__ == "__main__":
    sys.exit(main())
