"""HOME Menu icon (48x48) and banner (256x128)."""
import base64
import html
import re

from .common import InjectError, run

PNG = b"\x89PNG"
# Width of the "GAME BOY ADVANCE" strip on the left of every box
SPINE = 0.19
FONT = "Montserrat, 'Adwaita Sans', Cantarell, 'DejaVu Sans', sans-serif"


def to_png(data):
    """Any image the user drops in, as a PNG of at most 1024 px."""
    if len(data) > 20 * 1024 * 1024:
        raise InjectError("The image is larger than 20 MB")
    try:
        return run("ffmpeg", "-v", "error", "-protocol_whitelist", "pipe,fd", "-i", "pipe:0", "-frames:v", "1",
                   "-vf", "scale='min(1024,iw)':'min(1024,ih)':force_original_aspect_ratio=decrease,format=rgba",
                   "-f", "image2pipe", "-c:v", "png", "pipe:1", stdin=data)
    except InjectError:
        raise InjectError("This image could not be read")


def size(png):
    if not png.startswith(PNG):
        raise InjectError("Not a PNG image")
    return int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")


def _crop(png, x, y, w, h, out_w, out_h):
    return run("ffmpeg", "-v", "error", "-i", "pipe:0", "-frames:v", "1", "-vf",
               f"format=rgba,crop={w}:{h}:{x}:{y},scale={out_w}:{out_h}:flags=lanczos",
               "-f", "image2pipe", "-c:v", "png", "pipe:1", stdin=png)


def _cover(png, kind, out_w, out_h, zoom=1.0, fx=0.5, fy=0.5, spine=False):
    """Fills out_w x out_h with the image, keeping its proportions."""
    w, h = size(png)
    left = int(w * SPINE) if kind == "boxart" and not spine and 0.9 < w / h < 1.15 else 0
    area = w - left
    scale = min(area / out_w, h / out_h) / max(1.0, min(4.0, zoom))
    cw, ch = max(1, int(out_w * scale)), max(1, int(out_h * scale))
    return _crop(png, left + int((area - cw) * fx), int((h - ch) * fy), cw, ch, out_w, out_h)


def _contain(png, max_w, max_h):
    w, h = size(png)
    scale = min(max_w / w, max_h / h)
    ow, oh = max(1, round(w * scale)), max(1, round(h * scale))
    return _crop(png, 0, 0, w, h, ow, oh), ow, oh


def _image(png, x, y, w, h, extra=""):
    data = base64.b64encode(png).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" {extra} href="data:image/png;base64,{data}"/>'


def _svg(w, h, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
           f'viewBox="0 0 {w} {h}">{body}</svg>')
    return run("rsvg-convert", "-w", w, "-h", h, "--unlimited", stdin=svg.encode())


def _initials(title):
    words = [w for w in re.split(r"[\s\-:]+", title) if w and w[0].isalnum()]
    return "".join(w[0] for w in words[:3]).upper() or "GBA"


def wrap(text, width, lines):
    if " - " in text:
        # Series and subtitle read better on separate lines
        head, tail = text.split(" - ", 1)
        head = wrap(head, width, lines)
        return head + wrap(tail, width, lines - len(head)) if len(head) < lines else head
    out = []
    for word in text.split():
        if out and len(out[-1]) + 1 + len(word) <= width:
            out[-1] += " " + word
        else:
            out.append(word)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][:width - 1].rstrip(" -:") + "…"
    return out


def placeholder(title):
    """Stands in for artwork: the game's initials on a screen."""
    return _svg(240, 240, '<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#5d6791"/>'
                '<stop offset="1" stop-color="#343b60"/></linearGradient></defs>'
                '<rect width="240" height="240" fill="url(#g)"/>'
                f'<text x="120" y="148" font-family="{FONT}" font-weight="700" font-size="84" fill="#fff" '
                f'text-anchor="middle">{html.escape(_initials(title))}</text>')


def icon(png, kind, zoom=1.0, fx=0.5, fy=0.5, spine=False):
    if kind == "logo":
        picture, w, h = _contain(png, 42, 42)
        inner = _image(picture, 24 - w / 2, 24 - h / 2, w, h)
    else:
        inner = _image(_cover(png, kind, 44, 44, zoom, fx, fy, spine), 2, 2, 44, 44)
    return _svg(48, 48, '<defs><linearGradient id="f" x2="0" y2="1"><stop stop-color="#fff"/>'
                '<stop offset="1" stop-color="#b4bac4"/></linearGradient></defs>'
                '<rect width="48" height="48" fill="url(#f)"/>'
                '<rect x="1.5" y="1.5" width="45" height="45" fill="#4b5361"/>' + inner)


def banner(png, kind, title, year):
    """Artwork on the left; a plate with the name and release year on the right."""
    max_w, max_h = (112, 108) if kind != "logo" else (116, 84)
    picture, w, h = _contain(png, max_w, max_h)
    x, y = 8 + (112 - w) // 2, (120 - h) // 2 + 2
    frame = ""
    if kind != "logo":
        frame = (f'<rect x="{x - 1}" y="{y + 2}" width="{w + 4}" height="{h + 3}" rx="3" fill="#000" opacity=".35"/>'
                 f'<rect x="{x - 2}" y="{y - 2}" width="{w + 4}" height="{h + 4}" rx="3" fill="#fff"/>')
    lines = wrap(title, 16, 3)
    font = 13 if len(lines) < 3 and max(map(len, lines), default=0) < 14 else 11.5
    step = font + 3
    top = 46 - (len(lines) - 1) * step / 2 + font * 0.35 - (4 if year else -3)
    text = "".join(f'<text x="188" y="{top + i * step:.1f}" font-family="{FONT}" font-weight="700" '
                   f'font-size="{font}" fill="#3c434e" text-anchor="middle">{html.escape(line)}</text>'
                   for i, line in enumerate(lines))
    if year:
        text += (f'<text x="188" y="80" font-family="{FONT}" font-weight="500" font-size="10" fill="#6d7581" '
                 f'text-anchor="middle">Released: {html.escape(year)}</text>')
    return _svg(256, 128, '<defs><linearGradient id="p" x2="0" y2="1"><stop stop-color="#fff"/>'
                '<stop offset="1" stop-color="#dfe3e8"/></linearGradient>'
                '<linearGradient id="o" x2="0" y2="1"><stop stop-color="#e57a3c"/>'
                '<stop offset="1" stop-color="#c9552a"/></linearGradient>'
                '<clipPath id="c"><rect x="126" y="10" width="124" height="106" rx="9"/></clipPath></defs>'
                '<rect x="126" y="13" width="124" height="106" rx="9" fill="#000" opacity=".3"/>'
                '<g clip-path="url(#c)"><rect x="126" y="10" width="124" height="106" fill="url(#p)"/>'
                '<rect x="126" y="88" width="124" height="28" fill="url(#o)"/>'
                f'<text x="188" y="100" font-family="{FONT}" font-weight="700" font-size="10" fill="#fff" '
                'text-anchor="middle">Virtual Console</text>'
                f'<text x="188" y="111" font-family="{FONT}" font-weight="500" font-size="8" fill="#ffe9dc" '
                'text-anchor="middle">Game Boy Advance</text></g>'
                '<rect x="126.5" y="10.5" width="123" height="105" rx="8.5" fill="none" stroke="#9aa2ad"/>'
                + text + frame + _image(picture, x, y, w, h))
