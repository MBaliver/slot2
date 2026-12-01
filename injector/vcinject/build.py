import pathlib
import re
import shutil
import tempfile
import time
import zlib

from . import art, banner3d
from .common import InjectError, RUNTIME, run
from .rom import ascii_name

EXTRA_SERVICES = ["gsp::Lcd", "ir:rst"]
SAVE_TYPES = ["", "SRAM", "SRAM512", "EEPROM", "EEPROM512", "FLASH512", "FLASH1M", "NONE"]
# Same order, choices and defaults as the Options page in vc-ui.c
OPTIONS = [
    {"key": "screen", "label": "Screen Size", "choices": ["Pixel perfect", "Fit", "Stretch"], "default": 1},
    {"key": "filter", "label": "Filter", "choices": ["Sharp", "Smooth"], "default": 0},
    {"key": "ghosting", "label": "Ghosting", "choices": ["Off", "On"], "default": 0},
    {"key": "zr", "label": "ZR Button", "choices": ["Hold for fast forward", "Toggle fast forward", "Off"], "default": 0},
    {"key": "zl", "label": "ZL Button", "choices": ["Quick Save", "Off"], "default": 0},
    {"key": "cstick", "label": "C-Stick", "choices": ["Change slot", "Off"], "default": 0},
    {"key": "bottom", "label": "Touch Screen", "choices": ["Controls", "Dimmed", "Off"], "default": 0},
    {"key": "ffspeed", "label": "Fast Forward", "choices": ["2x", "3x", "4x"], "default": 2},
    {"key": "night", "label": "Night Mode", "choices": ["Off", "On"], "default": 0},
]


def unique_id(rom, save_name):
    return 0xA0000 | (zlib.crc32((rom.code + rom.internal + save_name + ".gba").encode()) & 0xFFFF)


def title_id(rom, save_name):
    return f"00040000{unique_id(rom, save_name) << 8:08X}"


def settings_ini(rom, settings, save_type, stamp):
    if save_type not in SAVE_TYPES:
        raise InjectError("Unknown save type")
    lines = [f"stamp={stamp}", f"code={rom.code if re.fullmatch('[A-Z0-9]{4}', rom.code) else ''}"]
    if save_type:
        lines.append(f"savetype={save_type}")
    for option in OPTIONS:
        value = int(settings.get(option["key"], option["default"]))
        if not 0 <= value < len(option["choices"]):
            raise InjectError(f"Invalid value for {option['label']}")
        lines.append(f"{option['key']}={value}")
    return "\n".join(lines) + "\n"


def _replace(text, pattern, line):
    text, count = re.subn(pattern, lambda _: line, text, count=1, flags=re.M)
    if not count:
        raise InjectError("runtime/cia.rsf is not the expected file")
    return text


def _rsf(rom, title, uid, romfs):
    rsf = (RUNTIME / "cia.rsf").read_text()
    product = rom.code if re.fullmatch(r"[A-Z0-9]{4}", rom.code) else "MGBA"
    rsf = _replace(rsf, r"^\s*Title\s*:.*$", f'  Title : "{ascii_name(title, "mGBA")[:8]}"')
    rsf = _replace(rsf, r"^\s*ProductCode\s*:.*$", f'  ProductCode : "CTR-P-{product}"')
    rsf = _replace(rsf, r"^\s*UniqueId\s*:.*$", f"  UniqueId : 0x{uid:05X}")
    rsf = _replace(rsf, r"^#RomFs:\s*$", "RomFs:")
    rsf = _replace(rsf, r"^\s*#RootPath\s*:.*$", f'  RootPath : "{romfs}"')
    for service in EXTRA_SERVICES:
        if f"- {service}\n" not in rsf:
            rsf = rsf.replace("   - ir:u\n", f"   - ir:u\n   - {service}\n", 1)
    return rsf


def build(rom, spec, pictures, out, progress=lambda text: None):
    """spec: title, publisher, year, saveName, saveType, settings and the icon's
    zoom, focus and spine. pictures: {"icon": (png, kind), "banner": (png, kind)}."""
    if not (RUNTIME / "vc.elf").exists():
        raise InjectError("The emulator runtime is missing. Run emulator/build.sh first.")
    title = (spec.get("title") or "").strip() or rom.stem
    publisher = (spec.get("publisher") or "").strip() or "Unknown"
    save_name = ascii_name(spec.get("saveName") or title)
    with tempfile.TemporaryDirectory(prefix="vcinject-") as folder:
        work = pathlib.Path(folder)
        romfs = work / "romfs"
        romfs.mkdir()
        # The file name decides where saves go on the SD card
        (romfs / f"{save_name}.gba").write_bytes(rom.data)
        (romfs / "filename").write_text(f"{save_name}.gba")
        (romfs / "title").write_text(title, encoding="utf-8")
        stamp = f"{time.time_ns() // 1000000:x}"
        (romfs / "vc.ini").write_text(
            settings_ini(rom, spec.get("settings") or {}, spec.get("saveType") or "", stamp))

        progress("Drawing the icon and banner")
        (work / "icon.png").write_bytes(icon(spec, title, pictures))
        if flat(spec):
            (work / "banner.png").write_bytes(banner(spec, title, pictures))
            banner_args = ["-i", work / "banner.png"]
        else:
            (work / "banner.cgfx").write_bytes(banner3d.save(model(spec, title, pictures)))
            banner_args = ["-ci", work / "banner.cgfx"]
        run("bannertool", "makesmdh", "-s", title[:63], "-l", title[:127], "-p", publisher[:63],
            "-i", work / "icon.png", "-o", work / "icon.smdh")
        run("bannertool", "makebanner", *banner_args, "-a", RUNTIME / "bios.wav",
            "-o", work / "banner.bnr")

        progress("Building the .cia")
        uid = unique_id(rom, save_name)
        (work / "game.rsf").write_text(_rsf(rom, title, uid, romfs))
        run("makerom", "-f", "cia", "-o", work / "game.cia", "-rsf", work / "game.rsf", "-target", "t",
            "-exefslogo", "-elf", RUNTIME / "vc.elf", "-icon", work / "icon.smdh",
            "-banner", work / "banner.bnr", "-major", "1", "-minor", "0", "-micro", "0")
        out = pathlib.Path(out)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(work / "game.cia", out)
    return out


def flat(spec):
    return spec.get("bannerStyle") == "flat"


def _picture(pictures, use, title):
    return pictures.get(use) or (art.placeholder(title), "upload")


def _year(spec):
    return re.sub(r"\D", "", str(spec.get("year") or ""))[:4]


def icon(spec, title, pictures):
    def number(key, default, top):
        return max(0.0, min(top, float(spec.get(key, default))))

    png, kind = _picture(pictures, "icon", title)
    return art.icon(png, kind, number("zoom", 1, 4), number("focusX", .5, 1),
                    number("focusY", .5, 1), bool(spec.get("spine")))


def model(spec, title, pictures):
    return banner3d.make(_picture(pictures, "banner", title)[0], title, _year(spec))


def banner(spec, title, pictures):
    """The banner as a picture; for the 3D one, its front view."""
    if flat(spec):
        png, kind = _picture(pictures, "banner", title)
        return art.banner(png, kind, title, _year(spec))
    return banner3d.render(model(spec, title, pictures))
