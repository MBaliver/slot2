#!/usr/bin/env python3
"""Writes games.json and art.json, the data the web page uses, into a folder."""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "injector"))
from slot2app import db  # noqa: E402

out = pathlib.Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
games = [[crc, g["name"], g["serial"], g.get("publisher", ""), g.get("year", "")] for crc, g in db.games().items()]
art = {kind: sorted(db._art_index(kind)) for kind in db.KINDS}
# An incomplete download must not replace a good page
assert len(games) > 2000 and all(len(art[kind]) > 1000 for kind in ("boxart", "title", "snap")), "data is incomplete"
for name, value in (("games", games), ("art", art)):
    (out / f"{name}.json").write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
print(len(games), "games,", {kind: len(names) for kind, names in art.items()})
