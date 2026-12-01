#!/usr/bin/env bash
# Builds makerom and bannertool as WebAssembly modules into _site/wasm/.
# Emscripten 7.0.1 was used. Sources and emsdk live in $WASM_CACHE.
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
HERE=$PWD/_site/wasm
CACHE="${WASM_CACHE:-$HOME/.cache/vc-wasm}"; mkdir -p "$CACHE" "$HERE"; cd "$CACHE"
fetch() {   # folder url commit
    [ -d "$1/.git" ] && return
    git init -q "$1"; git -C "$1" fetch -q --depth 1 "$2" "$3"; git -C "$1" checkout -q FETCH_HEAD
}
fetch Project_CTR https://github.com/3DSGuy/Project_CTR.git e8f5f529c54ff9b22a2491a480ffa69206bf7b19   # makerom v0.19.0
fetch bannertool https://github.com/Epicpkmn11/bannertool.git e21f280f0336b6e9dfa5a8a76684c9cea2bd0d3b # v1.2.2
if ! command -v emcc >/dev/null; then
    [ -d emsdk ] || git clone -q --depth 1 https://github.com/emscripten-core/emsdk.git
    (cd emsdk && ./emsdk install 7.0.1 && ./emsdk activate 7.0.1) >/dev/null
    set +u; source emsdk/emsdk_env.sh >/dev/null 2>&1; set -u
fi
LINK="-sMODULARIZE=1 -sEXPORT_ES6=1 -sALLOW_MEMORY_GROWTH=1 -sMAXIMUM_MEMORY=1GB -sINVOKE_RUN=0 -sEXIT_RUNTIME=1
 -sEXPORTED_RUNTIME_METHODS=callMain,FS,HEAPU8 -sENVIRONMENT=web,worker,node -sSTACK_SIZE=4MB -sFORCE_FILESYSTEM=1"
M=Project_CTR/makerom; D=$M/deps
emcc -O2 -std=gnu11 -w -I$D/libmbedtls/include -I$D/libblz/include -I$D/libyaml/include \
    $(find $M/src $D/*/src -name '*.c' | grep -v /test) -o "$HERE/makerom.mjs" $LINK -sEXPORT_NAME=makerom
mkdir -p obj; for f in $(find bannertool/source -name '*.c'); do emcc -O2 -w -c "$f" -o "obj/$(basename "$f").o"; done
em++ -O2 -w -std=c++17 -DVERSION_MAJOR=1 -DVERSION_MINOR=2 -DVERSION_MICRO=2 \
    $(find bannertool/source -name '*.cpp') obj/*.o -o "$HERE/bannertool.mjs" $LINK -sEXPORT_NAME=bannertool
ls -l "$HERE"
