#!/usr/bin/env bash
# Fetches mGBA, applies the touch screen UI and builds it for New 3DS.
# Needs devkitPro (3ds-dev, 3ds-zlib, 3ds-libpng), git and cmake.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")"
COMMIT=134f58970928c8459f628e931f8ce00e70c4912f
export DEVKITPRO="${DEVKITPRO:-/opt/devkitpro}"
export DEVKITARM="${DEVKITARM:-$DEVKITPRO/devkitARM}"
[ -x ../injector/runtime/makerom ] || ../tools/fetch-3ds-tools.sh
export PATH="$PWD/../injector/runtime:$DEVKITPRO/tools/bin:$DEVKITARM/bin:$PATH"

if [ ! -d mgba/.git ]; then
    git init -q mgba
    git -C mgba fetch -q --depth 1 https://github.com/mgba-emu/mgba.git "$COMMIT"
    git -C mgba checkout -q FETCH_HEAD
    git -C mgba apply ../mgba-vc.patch
fi
cmake -S mgba -B build -DCMAKE_TOOLCHAIN_FILE="$PWD/mgba/src/platform/3ds/CMakeToolchain.txt" \
    -DCMAKE_BUILD_TYPE=Release -DUSE_JSON_C=OFF -DUSE_LUA=OFF -DUSE_FREETYPE=OFF -DUSE_ELF=OFF \
    -DUSE_SQLITE3=OFF -DUSE_LIBZIP=OFF -DUSE_MINIZIP=OFF -DUSE_EPOXY=OFF -DUSE_FFMPEG=OFF -DUSE_LZMA=OFF \
    -DUSE_DISCORD_RPC=OFF -DUSE_EDITLINE=OFF -DENABLE_PYTHON=OFF -DBUILD_QT=OFF -DBUILD_SDL=OFF
cmake --build build --target mgba.elf -j"$(nproc)"

mkdir -p ../injector/runtime
"$DEVKITARM/bin/arm-none-eabi-strip" -o ../injector/runtime/vc.elf build/3ds/mgba.elf
cp build/3ds/cia.rsf ../injector/runtime/cia.rsf
cp mgba/src/platform/3ds/bios.wav mgba/src/platform/3ds/banner.cgfx ../injector/runtime/
echo "injector/runtime updated"
