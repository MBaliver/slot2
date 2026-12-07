import io
import pathlib
import re
import zipfile
import zlib

from .common import InjectError

MAX_SIZE = 32 * 1024 * 1024


class Rom:
    def __init__(self, data, file_name):
        if len(data) < 0xC0:
            raise InjectError(f"{file_name} is too small to be a GBA ROM")
        if len(data) > MAX_SIZE:
            raise InjectError(f"{file_name} is larger than 32 MB, the limit for GBA")
        # Every licensed and homebrew cartridge carries this fixed byte
        if data[0xB2] != 0x96:
            raise InjectError(f"{file_name} is not a GBA ROM")
        self.data = data
        self.stem = pathlib.PurePath(file_name).stem
        self.crc = f"{zlib.crc32(data):08X}"
        self.internal = data[0xA0:0xAC].decode("ascii", "replace").strip("\0 ")
        self.code = data[0xAC:0xB0].decode("ascii", "replace").strip("\0 ")


def read(raw, file_name):
    """Accepts a .gba, or a .zip holding one."""
    if not raw.startswith(b"PK\x03\x04"):
        return Rom(raw, file_name)
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            for info in archive.infolist():
                if info.filename.lower().endswith((".gba", ".agb")):
                    if info.file_size > MAX_SIZE:
                        raise InjectError(f"{info.filename} is larger than 32 MB, the limit for GBA")
                    return Rom(archive.read(info), info.filename)
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError) as error:
        raise InjectError(f"Could not open {file_name}: {error}")
    raise InjectError(f"There is no .gba file inside {file_name}")


def clean_title(name):
    """'Medabots - Rokusho Version (U)' -> 'Medabots - Rokusho Version'"""
    title = re.sub(r"\s*[\(\[][^\)\]]*[\)\]]", "", name).strip()
    # No-Intro moves the article to the end: 'Legend of Zelda, The - ...'
    title = re.sub(r"^(.*?), (The|An|A)( - |$)", r"\2 \1\3", title)
    return title or name


def ascii_name(text, fallback="game"):
    return re.sub(r"[^A-Za-z0-9 ._\-]", "", text).strip(" .")[:100] or fallback
