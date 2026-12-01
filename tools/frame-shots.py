#!/usr/bin/env python3
"""Frames dual-screen captures (400x480, top over bottom) for the README.

    tools/frame-shots.py SHOTS_DIR        # writes docs/screenshots/*.png

Needs rsvg-convert. Captures come from tools/devcmd.py ("shot NAME").
"""
import base64
import pathlib
import subprocess
import sys

OUT = pathlib.Path(__file__).resolve().parent.parent / "docs/screenshots"
BACK, EDGE, ACCENT = "#14171c", "#2a3038", "#e57a3c"
W, H = 428, 520


def picture(png, x, y, scale=1.0):
    """Both screens, the bottom one centred under the top one."""
    data = "data:image/png;base64," + base64.b64encode(png.read_bytes()).decode()
    part = lambda sx, sy, w, h, px, py: (
        f'<svg x="{px}" y="{py}" width="{w * scale}" height="{h * scale}" viewBox="{sx} {sy} {w} {h}">'
        f'<image width="400" height="480" href="{data}" style="image-rendering:{"pixelated" if scale == 1 else "auto"}"/></svg>'
        f'<rect x="{px - .5}" y="{py - .5}" width="{w * scale + 1}" height="{h * scale + 1}" fill="none" stroke="{EDGE}"/>')
    return (part(0, 0, 400, 240, x, y)
            + f'<path d="M{x} {y + 246 * scale}h{400 * scale}" stroke="{EDGE}"/>'
            + part(40, 240, 320, 240, x + 40 * scale, y + 252 * scale))


def write(name, w, h, body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}">{body}</svg>'
    subprocess.run(["rsvg-convert", "--unlimited", "-o", str(OUT / name)], input=svg.encode(), check=True)


def card(x, y, w, h, stroke, width=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{BACK}" stroke="{stroke}" stroke-width="{width}"/>'


shots = pathlib.Path(sys.argv[1])
for png in sorted(shots.glob("day-*.png")) + sorted(shots.glob("night-*.png")):
    if png.stem != "night-hidden":  # Same as the day one
        write(png.name, W, H, card(.5, .5, W - 1, H - 1, EDGE) + picture(png, 14, 14))

stripes = ('<defs><pattern id="s" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
           '<rect width="12" height="12" fill="#0d0f12"/><rect width="6" height="12" fill="#101317"/></pattern></defs>'
           f'<rect x="1" y="1" width="1278" height="538" rx="18" fill="url(#s)" stroke="{ACCENT}" stroke-width="2"/>')
write("hero-showcase.png", 1280, 540, stripes
      + card(36, 54, 366, 446, EDGE) + picture(shots / "day-menu.png", 47, 65, .86)
      + card(878, 54, 366, 446, EDGE) + picture(shots / "night-slots.png", 889, 65, .86)
      + card(438, 25, 404, 490, ACCENT, 2) + picture(shots / "day-controls.png", 449, 36, .955))
