#!/usr/bin/env bash
# Assembles the web page in _site/. Run emulator/build.sh and tools/build-wasm.sh first.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
[ -f _site/wasm/makerom.mjs ] || { echo "Run tools/build-wasm.sh first" >&2; exit 1; }
mkdir -p _site/runtime _site/licenses
cp -r web/{index.html,style.css,app.js,worker.js,core,fonts} _site/
for f in vc.elf cia.rsf bios.wav banner.cgfx; do cp "injector/runtime/$f" _site/runtime/; done
cp LICENSE THIRD_PARTY.md docs/licenses/* _site/licenses/
[ -f _site/data/games.json ] && [ "${KEEP_DATA:-}" ] || python3 tools/make-data.py _site/data
du -sh _site
