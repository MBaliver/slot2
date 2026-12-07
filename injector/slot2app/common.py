import json
import os
import pathlib
import shutil
import subprocess

PACKAGE = pathlib.Path(__file__).resolve().parent
RUNTIME = PACKAGE.parent / "runtime"


class InjectError(Exception):
    """Something the user can read and act on."""


def _base(variable, default):
    base = pathlib.Path(os.environ.get(variable) or pathlib.Path.home() / default)
    old, new = base / "vcinject", base / "slot2"  # the project was called VC Injector before
    if old.is_dir() and not new.exists():
        try:
            old.rename(new)
        except OSError:
            return old
    return new


CACHE = _base("XDG_CACHE_HOME", ".cache")
CONFIG_FILE = _base("XDG_CONFIG_HOME", ".config") / "config.json"
DEFAULT_CONFIG = {"host": "3ds.local", "keepCia": False}


def load_config():
    config = dict(DEFAULT_CONFIG)
    try:
        saved = json.loads(CONFIG_FILE.read_text())
        config.update({k: saved[k] for k in DEFAULT_CONFIG if k in saved})
    except (OSError, ValueError):
        pass
    return config


def save_config(changes):
    config = load_config()
    config.update({k: v for k, v in changes.items() if k in DEFAULT_CONFIG})
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_FILE.write_text(json.dumps(config, indent=2))
    return config


def tool(name):
    bundled = RUNTIME / name
    if bundled.exists():
        return str(bundled)
    found = shutil.which(name)
    if not found:
        raise InjectError(f"{name} is not installed")
    return found


def run(name, *args, stdin=None):
    result = subprocess.run([tool(name), *map(str, args)], input=stdin, capture_output=True)
    if result.returncode:
        output = (result.stdout + result.stderr).decode("utf-8", "replace").strip()
        raise InjectError(f"{name} failed: {output[-600:]}")
    return result.stdout
