#!/usr/bin/env bash
# Downloads makerom and bannertool (Linux x86_64) and checks them.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
OUT=../injector/runtime
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT"
get() {   # url sha256 member
    curl -fsSL -o "$TMP/tool.zip" "$1"
    echo "$2  $TMP/tool.zip" | sha256sum -c --quiet
    python3 -I -c 'import sys, zipfile; sys.stdout.buffer.write(zipfile.ZipFile(sys.argv[1]).read(sys.argv[2]))' \
        "$TMP/tool.zip" "$3" > "$OUT/$(basename "$3")"
    chmod +x "$OUT/$(basename "$3")"
}
get https://github.com/3DSGuy/Project_CTR/releases/download/makerom-v0.19.0/makerom-v0.19.0-ubuntu_x86_64.zip \
    287b809dec064e0ad597e3d272c49ecb7eed41693d5ee6fef9d8a8aa24c2497e makerom
get https://github.com/Epicpkmn11/bannertool/releases/download/v1.2.2/bannertool.zip \
    e4259c08fe8944ebadd5f4b96f9a8603e5427338074cfc46323fbbc3410d51ed linux-x86_64/bannertool
echo "makerom and bannertool ready"
