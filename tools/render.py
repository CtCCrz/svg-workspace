#!/usr/bin/env python3
"""SVG -> PNG renderer with exact-size verification.

Uses the resvg binary in tools/bin/ (run tools/setup.sh first) and the
bundled fonts in fonts/. Verifies the output PNG's pixel size against the
SVG canvas size (or the explicitly requested size) and prints PASS/FAIL.

Usage:
    python3 tools/render.py <file.svg> [--out out.png] [--width N] [--height N]
"""
import argparse
import glob
import os
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", head[16:24])
    return (w, h)


def svg_canvas_size(path):
    import re
    with open(path, encoding="utf-8") as f:
        head = f.read(4096)
    m = re.search(r'<svg[^>]*\bwidth="([\d.]+)"[^>]*\bheight="([\d.]+)"', head)
    if m:
        return (round(float(m.group(1))), round(float(m.group(2))))
    m = re.search(r'<svg[^>]*\bheight="([\d.]+)"[^>]*\bwidth="([\d.]+)"', head)
    if m:
        return (round(float(m.group(2))), round(float(m.group(1))))
    # Illustrator exports often omit width/height; fall back to viewBox.
    m = re.search(r'<svg[^>]*\bviewBox="([\d.\-]+)\s+([\d.\-]+)\s+([\d.]+)\s+([\d.]+)"', head)
    if m:
        return (round(float(m.group(3))), round(float(m.group(4))))
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("svg")
    ap.add_argument("--out", default=None)
    ap.add_argument("--width", type=int, default=None)
    ap.add_argument("--height", type=int, default=None)
    args = ap.parse_args()

    resvg = os.path.join(ROOT, "tools", "bin", "resvg")
    if not os.path.exists(resvg):
        resvg = "resvg"  # fall back to PATH
    out = args.out or os.path.splitext(args.svg)[0] + ".png"

    cmd = [resvg]
    fonts = sorted(set(glob.glob(os.path.join(ROOT, "fonts", "**", "*.ttf"), recursive=True) +
                       glob.glob(os.path.join(ROOT, "fonts", "**", "*.otf"), recursive=True) +
                       glob.glob(os.path.join(ROOT, "fonts", "**", "*.ttc"), recursive=True)))
    for fnt in fonts:
        cmd += ["--use-font-file", fnt]
    if fonts:
        cmd += ["--font-family", "Noto Sans JP"]
    if args.width:
        cmd += ["--width", str(args.width)]
    if args.height:
        cmd += ["--height", str(args.height)]
    cmd += [args.svg, out]

    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL: resvg error\n" + r.stderr)
        return 1

    actual = png_size(out)
    expected = (args.width, args.height)
    if expected == (None, None):
        expected = svg_canvas_size(args.svg)
    elif expected[0] is None or expected[1] is None:
        canvas = svg_canvas_size(args.svg)
        if canvas:
            ratio = (args.width or args.height) / (canvas[0] if args.width else canvas[1])
            expected = (round(canvas[0] * ratio), round(canvas[1] * ratio))

    if actual and expected and actual == expected:
        print(f"PASS: {out} is exactly {actual[0]}x{actual[1]} px")
        return 0
    print(f"FAIL: expected {expected}, got {actual} ({out})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
