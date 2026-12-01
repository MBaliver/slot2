"""Game data (No-Intro names, publisher, year) and artwork from libretro."""
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

from .common import CACHE, InjectError
from .rom import clean_title

SYSTEM = "Nintendo - Game Boy Advance"
DATS = "https://raw.githubusercontent.com/libretro/libretro-database/master/metadat"
ART = "https://raw.githubusercontent.com/libretro-thumbnails/Nintendo_-_Game_Boy_Advance/master"
TREES = "https://api.github.com/repos/libretro-thumbnails/Nintendo_-_Game_Boy_Advance/git/trees"
KINDS = {"boxart": "Named_Boxarts", "title": "Named_Titles", "snap": "Named_Snaps", "logo": "Named_Logos"}
MAX_AGE = 30 * 24 * 3600

_lock = threading.RLock()
_memory = {}


def _get(url):
    headers = {"User-Agent": "vcinject"}
    if os.environ.get("GITHUB_TOKEN") and url.startswith("https://api.github.com/"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=20) as response:
        return response.read()


def _cached(name, url, max_age=MAX_AGE):
    """Contents of a URL kept on disk. An old copy is used when offline."""
    path = CACHE / name
    if path.exists() and (max_age is None or time.time() - path.stat().st_mtime < max_age):
        return path.read_bytes()
    try:
        data = _get(url)
    except (OSError, urllib.error.URLError):
        if path.exists():
            return path.read_bytes()
        raise InjectError("The game database could not be downloaded. Check the internet connection.")
    path.parent.mkdir(parents=True, exist_ok=True)
    # The preview and the thumbnail may ask for the same image at once
    partial = path.with_name(f"{path.name}.{threading.get_ident()}.part")
    partial.write_bytes(data)
    partial.replace(path)
    return data


def _dat(kind):
    url = f"{DATS}/{kind}/{urllib.parse.quote(SYSTEM)}.dat"
    return _cached(f"db/{kind}.dat", url).decode("utf-8", "replace")


def games():
    """All known games: {crc: {name, serial, publisher, year, genre}}"""
    with _lock:
        if "games" in _memory:
            return _memory["games"]
        found = {}
        for block in re.findall(r"^game \((.*?)^\)", _dat("no-intro"), re.S | re.M):
            name = re.search(r'^\s*name "(.*?)"\s*$', block, re.M)
            crc = re.search(r"\bcrc ([0-9A-Fa-f]{8})\b", block)
            serial = re.search(r'^\s*serial "(.*?)"', block, re.M)
            if name and crc:
                found[crc[1].upper()] = {"name": name[1], "serial": serial[1] if serial else ""}
        for kind, key in (("publisher", "publisher"), ("releaseyear", "year"), ("genre", "genre")):
            try:
                text = _dat(kind)
            except InjectError:
                continue
            for block in re.findall(r"^game \((.*?)^\)", text, re.S | re.M):
                value = re.search(rf'^\s*{kind} "(.*?)"', block, re.M)
                crc = re.search(r"\bcrc ([0-9A-Fa-f]{8})\b", block)
                if value and crc and crc[1].upper() in found:
                    found[crc[1].upper()][key] = value[1]
        _memory["games"] = found
        return found


def identify(rom):
    """Returns (entry, how): how is 'exact', 'code' (a hack, most likely) or ''."""
    known = games()
    if rom.crc in known:
        return known[rom.crc], "exact"
    if re.fullmatch(r"[A-Z0-9]{4}", rom.code):
        same = [g for g in known.values() if g["serial"] == rom.code]
        # Plain releases first: "(Rev 1)", "(Beta)" and others have longer names
        same.sort(key=lambda g: len(g["name"]))
        if same:
            return same[0], "code"
    return None, ""


def _art_index(kind):
    with _lock:
        key = f"art-{kind}"
        if key not in _memory:
            root = json.loads(_cached("db/art.json", f"{TREES}/master"))
            sha = next(t["sha"] for t in root["tree"] if t["path"] == KINDS[kind])
            tree = json.loads(_cached(f"db/art-{kind}.json", f"{TREES}/{sha}"))["tree"]
            _memory[key] = {t["path"][:-4] for t in tree if t["path"].endswith(".png")}
        return _memory[key]


def _file_name(name):
    return re.sub(r'[&*/:`<>?\\|"]', "_", name)


def art_options(name, limit=24):
    """Artwork for a game: its own first, then Virtual Console and other regions."""
    wanted = _file_name(name)
    base = clean_title(wanted).casefold()
    options = []
    for kind in KINDS:
        names = [n for n in _art_index(kind) if clean_title(n).casefold() == base]
        names.sort(key=lambda n: (n != wanted, not n.startswith(wanted), "(Beta" in n or "(Proto" in n, n))
        options += [{"kind": kind, "name": n} for n in names[:limit // len(KINDS)]]
    return options


def search(query, limit=30):
    words = query.casefold().split()
    names = sorted({g["name"] for g in games().values()} | _art_index("boxart"))
    hits = [n for n in names if all(w in n.casefold() for w in words)]
    hits.sort(key=lambda n: (not n.casefold().startswith(query.casefold()), len(n)))
    return hits[:limit]


def art(kind, name):
    """PNG bytes of one listed artwork."""
    if kind not in KINDS or name not in _art_index(kind):
        raise InjectError("This artwork is not in the database")
    for _ in range(3):
        data = _cached(f"art/{kind}/{name}.png", f"{ART}/{KINDS[kind]}/{urllib.parse.quote(name)}.png", None)
        if data.startswith(b"\x89PNG"):
            return data
        # A link: the file holds the name of the real one
        (CACHE / f"art/{kind}/{name}.png").unlink(missing_ok=True)
        target = data[:300].decode("utf-8", "replace").strip()
        name = target.rsplit("/", 1)[-1].removesuffix(".png")
        if name not in _art_index(kind):
            break
    raise InjectError("This artwork could not be read")
