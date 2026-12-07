"""3D banner: mGBA's handheld with the game on its screen, over a name plate."""
import functools
import html
import math

from . import art
from .cgfx import Cgfx
from .common import InjectError, RUNTIME, run

LIMIT = 0x80000             # what the HOME Menu accepts once decompressed
SCREEN = (-5.62, 5.66, -3.68, 4.70)   # x and y of the model's screen
VIEW = (-13.0, 13.0, -7.5, 5.5)       # what a full banner image covers
ATLAS = 256
SCREEN_H, PLATE_Y, PLATE_H = 190, 190, 58


def _pixels(png, w, h):
    raw = run("ffmpeg", "-v", "error", "-i", "pipe:0", "-frames:v", "1", "-vf",
              f"scale={w}:{h}:flags=lanczos,format=rgb24", "-f", "rawvideo", "pipe:1", stdin=png)
    if len(raw) != w * h * 3:
        raise InjectError("The banner image could not be read")
    return raw


def _atlas(png, title, year):
    """Screen image on top, name plate below, a strip of the plate's side at the end."""
    picture, w, h = art._contain(png, 252, SCREEN_H - 4)
    lines = art.wrap(title, 19, 2)
    rows = lines + ([f"Released: {year}"] if year else [])
    font = 15 if len(rows) < 3 else 13
    top = PLATE_Y + PLATE_H / 2 - (len(rows) - 1) * (font + 2) / 2 + font * .36
    text = "".join(f'<text x="168" y="{top + i * (font + 2):.1f}" font-family="{art.FONT}" font-weight="700" '
                   f'font-size="{font}" fill="#30353d" text-anchor="middle">{html.escape(row)}</text>'
                   for i, row in enumerate(rows))
    body = (f'<rect width="256" height="256" fill="#8d939b"/><rect width="256" height="{SCREEN_H}" fill="#0c0c10"/>'
            + art._image(picture, (256 - w) / 2, (SCREEN_H - h) / 2, w, h)
            + '<defs><linearGradient id="p" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" '
              'stop-color="#cfd4da"/></linearGradient><linearGradient id="b" x2="0" y2="1">'
              '<stop stop-color="#9aa1ab"/><stop offset="1" stop-color="#6b727d"/></linearGradient></defs>'
            f'<rect y="{PLATE_Y}" width="256" height="{PLATE_H}" fill="url(#p)"/>'
            f'<rect x="6" y="{PLATE_Y + 6}" width="72" height="{PLATE_H - 12}" rx="6" fill="url(#b)"/>'
            f'<g font-family="{art.FONT}" font-weight="700" font-style="italic" font-size="13" fill="#fff" '
            f'text-anchor="middle"><text x="42" y="{PLATE_Y + 26}">Game Boy</text>'
            f'<text x="42" y="{PLATE_Y + 43}">Advance</text></g>' + text)
    return _pixels(art._svg(256, 256, body), ATLAS, ATLAS)


def _uv(px, py):
    return px / ATLAS, 1 - py / ATLAS


def _plate():
    """A rounded plate with thickness: front face plus its side."""
    half_w, half_h, radius, depth, cy = 8.6, 1.95, 0.75, 0.9, -5.45
    outline = []
    for sx, sy, start in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for step in range(5):
            angle = math.radians(start + step * 22.5)
            outline.append((sx * (half_w - radius) + radius * math.cos(angle),
                            sy * (half_h - radius) + radius * math.sin(angle)))
    vertices, indices = [(0, cy, depth, *_uv(128, PLATE_Y + PLATE_H / 2))], []
    for x, y in outline:
        vertices.append((x, cy + y, depth, *_uv(128 + x / half_w * 127,
                                                PLATE_Y + PLATE_H / 2 - y / half_h * (PLATE_H / 2 - 1))))
    n = len(outline)
    for i in range(n):
        indices += [0, 1 + i, 1 + (i + 1) % n]
    side = len(vertices)
    for x, y in outline:
        vertices += [(x, cy + y, depth, *_uv(128, 253)), (x, cy + y, 0.0, *_uv(128, 253))]
    for i in range(n):
        a, b = side + 2 * i, side + 2 * ((i + 1) % n)
        indices += [a, a + 1, b, b, a + 1, b + 1]
    return vertices, indices


def _place(vertices):
    """Makes the handheld smaller, tilts it and moves it above the plate."""
    scale, ay, ax = 0.60, math.radians(-20), math.radians(10)
    out = []
    for x, y, z, u, v in vertices:
        x, z = x * math.cos(ay) + z * math.sin(ay), z * math.cos(ay) - x * math.sin(ay)
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        out.append((x * scale, y * scale + 1.35, z * scale + 1.2, u, v))
    return out


@functools.lru_cache(maxsize=1)
def _base():
    path = RUNTIME / "banner.cgfx"
    if not path.exists():
        raise InjectError("The 3D banner model is missing. Run emulator/build.sh first.")
    return path.read_bytes()


def make(png, title, year):
    model = Cgfx(_base())
    # A and B share one mesh, which frees the other for the screen and the plate
    (w, h, a), (_, _, b) = model.textures["A"], model.textures["B"]
    joined = b"".join(b[y * w * 3:(y + 1) * w * 3] + a[y * w * 3:(y + 1) * w * 3] for y in range(h))
    bv, bi = model.shapes["B"]
    av, ai = model.shapes["A"]
    model.textures["B"] = (w * 2, h, joined)
    model.shapes["B"] = ([(x, y, z, u / 2, v) for x, y, z, u, v in bv]
                         + [(x, y, z, u / 2 + .5, v) for x, y, z, u, v in av], bi + [i + len(bv) for i in ai])
    left, right, bottom, top = SCREEN
    # Just above the screen's own surface
    common = model.shapes["COMMON"][0]
    z = max(v[2] for v in common if left - 1 < v[0] < right + 1 and bottom - 1 < v[1] < top + 1) + 0.04
    screen = [(left, bottom, z, *_uv(0.5, SCREEN_H - 0.5)), (right, bottom, z, *_uv(255.5, SCREEN_H - 0.5)),
              (right, top, z, *_uv(255.5, 0.5)), (left, top, z, *_uv(0.5, 0.5))]
    for name, (vertices, indices) in model.shapes.items():
        model.shapes[name] = (_place(vertices), indices)
    plate, plate_indices = _plate()
    model.shapes["A"] = (_place(screen) + plate, [0, 1, 2, 0, 2, 3] + [i + 4 for i in plate_indices])
    model.textures["A"] = (ATLAS, ATLAS, _atlas(png, title, year))
    return model


def save(model):
    data = model.save()
    if len(data) > LIMIT:
        raise InjectError("The 3D banner is too large for the HOME Menu")
    return data


def render(model, width=512, height=256):
    """What the banner looks like from the front, as a PNG."""
    left, right, bottom, top = VIEW
    sx, sy = width / (right - left), height / (top - bottom)
    out, depth = bytearray(width * height * 4), [-1e9] * (width * height)
    for name, (vertices, indices) in model.shapes.items():
        tw, th, texels = model.textures[name]
        points = [((x - left) * sx, (top - y) * sy, z) for x, y, z, _, _ in vertices]
        for t in range(0, len(indices) - 2, 3):
            a, b, c = indices[t:t + 3]
            (x0, y0, z0), (x1, y1, z1), (x2, y2, z2) = points[a], points[b], points[c]
            area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if area >= -1e-9:  # Facing away
                continue
            (u0, v0), (u1, v1), (u2, v2) = vertices[a][3:], vertices[b][3:], vertices[c][3:]
            for y in range(max(0, int(min(y0, y1, y2))), min(height, int(max(y0, y1, y2)) + 2)):
                for x in range(max(0, int(min(x0, x1, x2))), min(width, int(max(x0, x1, x2)) + 2)):
                    w1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / area
                    w2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / area
                    w0 = 1 - w1 - w2
                    if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6:
                        continue
                    z, at = w0 * z0 + w1 * z1 + w2 * z2, y * width + x
                    if z <= depth[at]:
                        continue
                    depth[at] = z
                    tx = min(tw - 1, max(0, int((w0 * u0 + w1 * u1 + w2 * u2) * tw)))
                    ty = min(th - 1, max(0, int((1 - (w0 * v0 + w1 * v1 + w2 * v2)) * th)))
                    i = (ty * tw + tx) * 3
                    out[at * 4:at * 4 + 4] = texels[i:i + 3] + b"\xff"
    return run("ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{width}x{height}",
               "-i", "pipe:0", "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "pipe:1", stdin=bytes(out))
