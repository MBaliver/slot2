import argparse
import pathlib
import sys
import webbrowser

from . import art, build, db, rom
from .common import InjectError, load_config
from .console import Console
from .server import serve


def pick(options, *kinds):
    for kind in kinds:
        for option in options:
            if option["kind"] == kind:
                return option
    return None


def build_one(path, args):
    game = rom.read(path.read_bytes(), path.name)
    entry, how = None, ""
    try:
        entry, how = db.identify(game)
    except InjectError as error:
        print(f"warning: {error}", file=sys.stderr)
    entry = entry or {}
    file_title = rom.clean_title(game.stem)
    title = args.title or (rom.clean_title(entry["name"]) if how == "exact" else file_title)
    spec = {"title": title, "publisher": args.publisher or entry.get("publisher", ""),
            "year": args.year or entry.get("year", ""),
            # Saves follow the file name, so they survive a change of title
            "saveName": args.save_name or rom.ascii_name(file_title, game.code or "game"),
            "saveType": args.save_type, "bannerStyle": args.banner,
            "settings": {o["key"]: getattr(args, o["key"]) for o in build.OPTIONS}}
    pictures = {}
    if args.art:
        picture = art.to_png(args.art.read_bytes())
        pictures = {"icon": (picture, "upload"), "banner": (picture, "upload")}
    elif entry:
        options = db.art_options(entry["name"])
        for use, kinds in (("icon", ("boxart", "title", "snap")), ("banner", ("boxart", "title", "snap") if args.banner == "flat" else ("title", "snap", "boxart"))):
            chosen = pick(options, *kinds)
            if chosen:
                pictures[use] = (db.art(chosen["kind"], chosen["name"]), chosen["kind"])

    out = args.out / (rom.ascii_name(title, spec["saveName"]) + ".cia")
    build.build(game, spec, pictures, out, lambda text, part=None: None)
    print(f"{out}  (title ID {build.title_id(game, spec['saveName'])}, {entry.get('name', 'not in the database')})")
    if args.install:
        last = [""]

        def progress(text, part=None):
            if text != last[0]:
                print("  " + text, flush=True)
            last[0] = text

        config = load_config()
        Console(args.host or config["host"]).send_and_install(str(out), progress, config["keepCia"])
        print("  Installed on the 3DS")


def main():
    parser = argparse.ArgumentParser(
        prog="slot2", description="Turns GBA backups into .cia files that boot straight into an mGBA frontend. "
        "Without ROMs, opens the app in the browser.")
    parser.add_argument("roms", nargs="*", type=pathlib.Path, help=".gba files, or .zip files holding one")
    parser.add_argument("--port", type=int, default=8630)
    parser.add_argument("--no-browser", action="store_true", help="only print the app's address")
    parser.add_argument("--out", type=pathlib.Path, default=pathlib.Path("."), help="folder for the .cia files")
    parser.add_argument("--install", action="store_true", help="send to the 3DS and install through 3dsDL")
    parser.add_argument("--host", help="3DS address")
    parser.add_argument("--title")
    parser.add_argument("--publisher")
    parser.add_argument("--year")
    parser.add_argument("--save-name", help="base name of the saves on the SD card")
    parser.add_argument("--save-type", default="", choices=build.SAVE_TYPES)
    parser.add_argument("--art", type=pathlib.Path, help="image for the icon and banner")
    parser.add_argument("--banner", default="3d", choices=("3d", "flat"), help="HOME Menu banner style")
    for option in build.OPTIONS:
        choices = ", ".join(f"{i}={c}" for i, c in enumerate(option["choices"]))
        parser.add_argument(f"--{option['key']}", type=int, default=option["default"],
                            choices=range(len(option["choices"])), help=choices)
    args = parser.parse_args()
    if not args.roms:
        return serve(args.port, (lambda url: None) if args.no_browser else webbrowser.open)
    if len(args.roms) > 1 and (args.title or args.art or args.save_name):
        parser.error("--title, --art and --save-name work with one ROM at a time")
    failed = False
    for path in args.roms:
        try:
            build_one(path, args)
        except (InjectError, OSError) as error:
            print(f"error: {path.name}: {error}", file=sys.stderr)
            failed = True
    sys.exit(failed)
